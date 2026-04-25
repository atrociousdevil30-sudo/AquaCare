"""
Improved Fish Disease Model Training Script
Uses transfer learning with MobileNetV2, enhanced augmentation, and cross-validation
"""

import os
import sys
import numpy as np
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping, ReduceLROnPlateau, LearningRateScheduler
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout, BatchNormalization
from tensorflow.keras.models import Model
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.regularizers import l2
from sklearn.model_selection import StratifiedKFold
import matplotlib.pyplot as plt
from pathlib import Path

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app.ml_model import DISEASE_CLASSES

# Dataset configuration
DATASET_PATH = r"c:\Users\atroc\CascadeProjects\aquaculture-advisory-system\fish disease\Freshwater Fish Disease Aquaculture in south asia\Train"
SHRIMP_DATASET_PATH = r"c:\Users\atroc\CascadeProjects\aquaculture-advisory-system\archive-1\archive\Augmented_shrimp"

# Map dataset folders to model disease classes
CLASS_MAPPING = {
    "Bacterial Red disease": "bacterial_red_disease",
    "Bacterial diseases - Aeromoniasis": "bacterial_aeromoniasis",
    "Bacterial gill disease": "bacterial_gill_disease",
    "Fungal diseases Saprolegniasis": "fungal_saprolegniasis",
    "Healthy Fish": "healthy_fish",
    "Parasitic diseases": "parasitic_diseases",
    "Viral diseases White tail disease": "viral_white_tail_disease",
    "WSSV": "wssv_shrimp"
}

# Improved training parameters
IMG_SIZE = (224, 224)
BATCH_SIZE = 16  # Smaller batch size for better generalization
EPOCHS = 100  # More epochs
VALIDATION_SPLIT = 0.2
INITIAL_LEARNING_RATE = 0.0001
NUM_FOLDS = 3  # K-fold cross-validation (reduced to 3 for now)


def load_and_preprocess_data():
    """Load images from both fish and shrimp dataset folders and prepare for training"""
    print("📁 Loading datasets...")
    print(f"   Fish dataset: {DATASET_PATH}")
    print(f"   Shrimp dataset: {SHRIMP_DATASET_PATH}")
    
    images = []
    labels = []
    
    # Load from fish dataset
    fish_dataset_path = Path(DATASET_PATH)
    if fish_dataset_path.exists():
        print(f"\n🗂️  Loading fish dataset...")
        disease_folders = [d for d in fish_dataset_path.iterdir() if d.is_dir()]
        
        print(f"   Found {len(disease_folders)} fish disease folders:")
        for folder in disease_folders:
            print(f"      - {folder.name}")
        
        for folder in disease_folders:
            folder_name = folder.name
            mapped_class = CLASS_MAPPING.get(folder_name)
            
            if mapped_class is None:
                print(f"   ⚠️  Warning: No mapping for {folder_name}, skipping...")
                continue
            
            class_idx = DISEASE_CLASSES.index(mapped_class)
            image_files = list(folder.glob("*.jpg")) + list(folder.glob("*.jpeg")) + list(folder.glob("*.png"))
            
            print(f"   📸 Loading {len(image_files)} images from {folder_name} -> {mapped_class} (index: {class_idx})")
            
            for img_path in image_files:
                try:
                    img = tf.keras.preprocessing.image.load_img(img_path, target_size=IMG_SIZE)
                    img_array = tf.keras.preprocessing.image.img_to_array(img)
                    img_array = img_array / 255.0
                    images.append(img_array)
                    labels.append(class_idx)
                except Exception as e:
                    print(f"   ❌ Error loading {img_path}: {e}")
    else:
        print(f"   ⚠️  Fish dataset path not found: {DATASET_PATH}")
    
    # Load from shrimp dataset
    shrimp_dataset_path = Path(SHRIMP_DATASET_PATH)
    if shrimp_dataset_path.exists():
        print(f"\n🗂️  Loading shrimp dataset...")
        shrimp_folders = [d for d in shrimp_dataset_path.iterdir() if d.is_dir()]
        
        print(f"   Found {len(shrimp_folders)} shrimp disease folders:")
        for folder in shrimp_folders:
            print(f"      - {folder.name}")
        
        for folder in shrimp_folders:
            folder_name = folder.name
            mapped_class = CLASS_MAPPING.get(folder_name)
            
            if mapped_class is None:
                print(f"   ⚠️  Warning: No mapping for {folder_name}, skipping...")
                continue
            
            class_idx = DISEASE_CLASSES.index(mapped_class)
            image_files = list(folder.glob("*.jpg")) + list(folder.glob("*.jpeg")) + list(folder.glob("*.png"))
            
            print(f"   📸 Loading {len(image_files)} images from {folder_name} -> {mapped_class} (index: {class_idx})")
            
            for img_path in image_files:
                try:
                    img = tf.keras.preprocessing.image.load_img(img_path, target_size=IMG_SIZE)
                    img_array = tf.keras.preprocessing.image.img_to_array(img)
                    img_array = img_array / 255.0
                    images.append(img_array)
                    labels.append(class_idx)
                except Exception as e:
                    print(f"   ❌ Error loading {img_path}: {e}")
    else:
        print(f"   ⚠️  Shrimp dataset path not found: {SHRIMP_DATASET_PATH}")
    
    images = np.array(images)
    labels = np.array(labels)
    
    print(f"\n✅ Loaded {len(images)} total images")
    print(f"📊 Classes distribution:")
    for i, class_name in enumerate(DISEASE_CLASSES):
        count = np.sum(labels == i)
        if count > 0:
            print(f"   {class_name}: {count} images")
    
    return images, labels


def create_improved_data_generators():
    """Create data generators with enhanced augmentation"""
    
    # Enhanced training data generator with more augmentation
    train_datagen = ImageDataGenerator(
        rotation_range=30,  # Increased rotation
        width_shift_range=0.3,  # Increased shift
        height_shift_range=0.3,
        horizontal_flip=True,
        vertical_flip=True,  # Added vertical flip
        zoom_range=0.3,  # Increased zoom
        brightness_range=[0.7, 1.3],  # Wider brightness range
        shear_range=0.2,  # Added shear
        channel_shift_range=0.1,  # Added channel shift
        fill_mode='nearest'
    )
    
    # Validation data generator (no augmentation)
    val_datagen = ImageDataGenerator()
    
    return train_datagen, val_datagen


def create_transfer_learning_model():
    """Create a model using MobileNetV2 with transfer learning"""
    
    # Load MobileNetV2 with pre-trained weights, excluding top layers
    base_model = MobileNetV2(
        weights='imagenet',
        include_top=False,
        input_shape=IMG_SIZE + (3,)
    )
    
    # Freeze the base model layers initially
    base_model.trainable = False
    
    # Add custom classification head
    x = base_model.output
    x = GlobalAveragePooling2D()(x)
    x = Dense(512, activation='relu', kernel_regularizer=l2(0.01))(x)
    x = BatchNormalization()(x)
    x = Dropout(0.5)(x)
    x = Dense(256, activation='relu', kernel_regularizer=l2(0.01))(x)
    x = BatchNormalization()(x)
    x = Dropout(0.4)(x)
    predictions = Dense(len(DISEASE_CLASSES), activation='softmax')(x)
    
    model = Model(inputs=base_model.input, outputs=predictions)
    
    return model, base_model


def lr_scheduler(epoch, lr):
    """Learning rate scheduler function"""
    if epoch < 10:
        return lr
    elif epoch < 30:
        return lr * 0.5
    elif epoch < 60:
        return lr * 0.1
    else:
        return lr * 0.01


def train_with_cross_validation():
    """Train model using k-fold cross-validation"""
    print("=" * 60)
    print("🐟 FISH DISEASE CLASSIFIER - IMPROVED TRAINING")
    print("=" * 60)
    
    # Load data
    images, labels = load_and_preprocess_data()
    
    if images is None or len(images) == 0:
        print("❌ No data loaded. Cannot train.")
        return
    
    # Convert labels to categorical
    num_classes = len(DISEASE_CLASSES)
    labels_categorical = tf.keras.utils.to_categorical(labels, num_classes)
    
    # Initialize k-fold cross-validation
    kfold = StratifiedKFold(n_splits=NUM_FOLDS, shuffle=True, random_state=42)
    
    fold_no = 1
    fold_accuracies = []
    
    for train_idx, val_idx in kfold.split(images, labels):
        print(f"\n{'='*60}")
        print(f"📊 FOLD {fold_no}/{NUM_FOLDS}")
        print(f"{'='*60}")
        
        # Split data
        X_train, X_val = images[train_idx], images[val_idx]
        y_train, y_val = labels_categorical[train_idx], labels_categorical[val_idx]
        
        print(f"   Training: {len(X_train)} images")
        print(f"   Validation: {len(X_val)} images")
        
        # Create data generators
        train_datagen, val_datagen = create_improved_data_generators()
        
        train_generator = train_datagen.flow(
            X_train, y_train,
            batch_size=BATCH_SIZE,
            shuffle=True
        )
        
        val_generator = val_datagen.flow(
            X_val, y_val,
            batch_size=BATCH_SIZE,
            shuffle=False
        )
        
        # Create model
        print("\n🤖 Creating transfer learning model...")
        model, base_model = create_transfer_learning_model()
        
        # Phase 1: Train with frozen base model
        print("\n📚 Phase 1: Training with frozen base model...")
        model.compile(
            optimizer=Adam(learning_rate=INITIAL_LEARNING_RATE),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        checkpoint_path = f"backend/data/models/fish_disease_model_fold{fold_no}_phase1.h5"
        os.makedirs(os.path.dirname(checkpoint_path), exist_ok=True)
        
        callbacks_phase1 = [
            ModelCheckpoint(
                checkpoint_path,
                monitor='val_accuracy',
                save_best_only=True,
                verbose=1
            ),
            EarlyStopping(
                monitor='val_loss',
                patience=15,
                restore_best_weights=True,
                verbose=1
            ),
            ReduceLROnPlateau(
                monitor='val_loss',
                factor=0.5,
                patience=5,
                min_lr=1e-7,
                verbose=1
            ),
            LearningRateScheduler(lr_scheduler, verbose=1)
        ]
        
        history_phase1 = model.fit(
            train_generator,
            steps_per_epoch=len(X_train) // BATCH_SIZE,
            epochs=30,
            validation_data=val_generator,
            validation_steps=len(X_val) // BATCH_SIZE,
            callbacks=callbacks_phase1,
            verbose=1
        )
        
        # Phase 2: Fine-tune with unfrozen top layers
        print("\n🔧 Phase 2: Fine-tuning with unfrozen layers...")
        base_model.trainable = True
        
        # Freeze bottom layers, unfreeze top layers
        for layer in base_model.layers[:100]:
            layer.trainable = False
        
        model.compile(
            optimizer=Adam(learning_rate=INITIAL_LEARNING_RATE / 10),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        checkpoint_path_phase2 = f"backend/data/models/fish_disease_model_fold{fold_no}_phase2.h5"
        
        callbacks_phase2 = [
            ModelCheckpoint(
                checkpoint_path_phase2,
                monitor='val_accuracy',
                save_best_only=True,
                verbose=1
            ),
            EarlyStopping(
                monitor='val_loss',
                patience=10,
                restore_best_weights=True,
                verbose=1
            ),
            ReduceLROnPlateau(
                monitor='val_loss',
                factor=0.5,
                patience=3,
                min_lr=1e-8,
                verbose=1
            )
        ]
        
        history_phase2 = model.fit(
            train_generator,
            steps_per_epoch=len(X_train) // BATCH_SIZE,
            epochs=EPOCHS - 30,
            validation_data=val_generator,
            validation_steps=len(X_val) // BATCH_SIZE,
            callbacks=callbacks_phase2,
            verbose=1
        )
        
        # Evaluate
        val_loss, val_acc = model.evaluate(val_generator, verbose=0)
        fold_accuracies.append(val_acc)
        
        print(f"\n📊 Fold {fold_no} Results:")
        print(f"   Validation Loss: {val_loss:.4f}")
        print(f"   Validation Accuracy: {val_acc:.4f}")
        
        fold_no += 1
    
    # Print overall results
    print(f"\n{'='*60}")
    print(f"📊 CROSS-VALIDATION RESULTS")
    print(f"{'='*60}")
    print(f"   Fold Accuracies: {[f'{acc:.4f}' for acc in fold_accuracies]}")
    print(f"   Mean Accuracy: {np.mean(fold_accuracies):.4f} ± {np.std(fold_accuracies):.4f}")
    
    # Train final model on all data
    print(f"\n{'='*60}")
    print(f"🎯 TRAINING FINAL MODEL ON ALL DATA")
    print(f"{'='*60}")
    
    train_datagen, val_datagen = create_improved_data_generators()
    
    # Split for final training
    from sklearn.model_selection import train_test_split
    X_train_final, X_val_final, y_train_final, y_val_final = train_test_split(
        images, labels_categorical,
        test_size=VALIDATION_SPLIT,
        random_state=42,
        stratify=labels
    )
    
    train_generator_final = train_datagen.flow(
        X_train_final, y_train_final,
        batch_size=BATCH_SIZE,
        shuffle=True
    )
    
    val_generator_final = val_datagen.flow(
        X_val_final, y_val_final,
        batch_size=BATCH_SIZE,
        shuffle=False
    )
    
    # Create final model
    model_final, base_model_final = create_transfer_learning_model()
    
    # Phase 1
    print("\n📚 Phase 1: Training with frozen base model...")
    model_final.compile(
        optimizer=Adam(learning_rate=INITIAL_LEARNING_RATE),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    final_checkpoint_path = "backend/data/models/fish_disease_model.h5"
    
    callbacks_final_phase1 = [
        ModelCheckpoint(
            final_checkpoint_path,
            monitor='val_accuracy',
            save_best_only=True,
            verbose=1
        ),
        EarlyStopping(
            monitor='val_loss',
            patience=15,
            restore_best_weights=True,
            verbose=1
        ),
        ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=5,
            min_lr=1e-7,
            verbose=1
        ),
        LearningRateScheduler(lr_scheduler, verbose=1)
    ]
    
    history_final_phase1 = model_final.fit(
        train_generator_final,
        steps_per_epoch=len(X_train_final) // BATCH_SIZE,
        epochs=30,
        validation_data=val_generator_final,
        validation_steps=len(X_val_final) // BATCH_SIZE,
        callbacks=callbacks_final_phase1,
        verbose=1
    )
    
    # Phase 2
    print("\n🔧 Phase 2: Fine-tuning with unfrozen layers...")
    base_model_final.trainable = True
    for layer in base_model_final.layers[:100]:
        layer.trainable = False
    
    model_final.compile(
        optimizer=Adam(learning_rate=INITIAL_LEARNING_RATE / 10),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    
    callbacks_final_phase2 = [
        ModelCheckpoint(
            final_checkpoint_path,
            monitor='val_accuracy',
            save_best_only=True,
            verbose=1
        ),
        EarlyStopping(
            monitor='val_loss',
            patience=10,
            restore_best_weights=True,
            verbose=1
        ),
        ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=3,
            min_lr=1e-8,
            verbose=1
        )
    ]
    
    history_final_phase2 = model_final.fit(
        train_generator_final,
        steps_per_epoch=len(X_train_final) // BATCH_SIZE,
        epochs=EPOCHS - 30,
        validation_data=val_generator_final,
        validation_steps=len(X_val_final) // BATCH_SIZE,
        callbacks=callbacks_final_phase2,
        verbose=1
    )
    
    # Final evaluation
    val_loss_final, val_acc_final = model_final.evaluate(val_generator_final, verbose=0)
    print(f"\n📊 Final Model Results:")
    print(f"   Validation Loss: {val_loss_final:.4f}")
    print(f"   Validation Accuracy: {val_acc_final:.4f}")
    
    # Save final model
    model_final.save(final_checkpoint_path)
    print(f"\n💾 Final model saved to: {final_checkpoint_path}")
    
    # Plot training history
    plot_combined_history(history_final_phase1, history_final_phase2)
    
    print("\n✅ Training complete!")
    return fold_accuracies


def plot_combined_history(history1, history2):
    """Plot combined training history from both phases"""
    try:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
        
        # Combine histories
        combined_acc = history1.history['accuracy'] + history2.history['accuracy']
        combined_val_acc = history1.history['val_accuracy'] + history2.history['val_accuracy']
        combined_loss = history1.history['loss'] + history2.history['loss']
        combined_val_loss = history1.history['val_loss'] + history2.history['val_loss']
        
        # Accuracy plot
        ax1.plot(combined_acc, label='Train')
        ax1.plot(combined_val_acc, label='Validation')
        ax1.axvline(x=len(history1.history['accuracy']), color='r', linestyle='--', label='Fine-tuning start')
        ax1.set_title('Model Accuracy')
        ax1.set_xlabel('Epoch')
        ax1.set_ylabel('Accuracy')
        ax1.legend()
        ax1.grid(True)
        
        # Loss plot
        ax2.plot(combined_loss, label='Train')
        ax2.plot(combined_val_loss, label='Validation')
        ax2.axvline(x=len(history1.history['loss']), color='r', linestyle='--', label='Fine-tuning start')
        ax2.set_title('Model Loss')
        ax2.set_xlabel('Epoch')
        ax2.set_ylabel('Loss')
        ax2.legend()
        ax2.grid(True)
        
        plt.tight_layout()
        
        # Save plot
        plot_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'training_history_improved.png')
        plt.savefig(plot_path)
        print(f"📈 Training history plot saved to: {plot_path}")
        plt.close()
    except Exception as e:
        print(f"⚠️  Could not plot history: {e}")


if __name__ == "__main__":
    # Check TensorFlow GPU availability
    print(f"🔧 TensorFlow version: {tf.__version__}")
    print(f"💻 GPU Available: {tf.config.list_physical_devices('GPU')}")
    
    # Train the model with cross-validation
    train_with_cross_validation()
