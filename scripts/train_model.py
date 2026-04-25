"""
Fish Disease Model Training Script
Trains the CNN model on the dataset from 'fish disease' folder
"""

import os
import sys
import numpy as np
import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping, ReduceLROnPlateau
from sklearn.model_selection import train_test_split
import matplotlib.pyplot as plt
from pathlib import Path

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app.ml_model import FishDiseaseClassifier, DISEASE_CLASSES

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

# Training parameters
IMG_SIZE = (224, 224)
BATCH_SIZE = 32
EPOCHS = 50
VALIDATION_SPLIT = 0.2
LEARNING_RATE = 0.0001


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


def create_data_generators(X_train, X_val, y_train, y_val):
    """Create data generators with augmentation"""
    
    # Training data generator with augmentation
    train_datagen = ImageDataGenerator(
        rotation_range=20,
        width_shift_range=0.2,
        height_shift_range=0.2,
        horizontal_flip=True,
        zoom_range=0.2,
        brightness_range=[0.8, 1.2],
        fill_mode='nearest'
    )
    
    # Validation data generator (no augmentation)
    val_datagen = ImageDataGenerator()
    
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
    
    return train_generator, val_generator


def train_model():
    """Main training function"""
    print("=" * 60)
    print("🐟 FISH DISEASE CLASSIFIER - MODEL TRAINING")
    print("=" * 60)
    
    # Load data
    images, labels = load_and_preprocess_data()
    
    if images is None or len(images) == 0:
        print("❌ No data loaded. Cannot train.")
        return
    
    # Split into train and validation
    X_train, X_val, y_train, y_val = train_test_split(
        images, labels,
        test_size=VALIDATION_SPLIT,
        random_state=42,
        stratify=labels
    )
    
    print(f"\n📊 Dataset split:")
    print(f"   Training: {len(X_train)} images")
    print(f"   Validation: {len(X_val)} images")
    
    # Create data generators
    train_gen, val_gen = create_data_generators(X_train, X_val, y_train, y_val)
    
    # Initialize model
    print("\n🤖 Initializing CNN model...")
    classifier = FishDiseaseClassifier()
    model = classifier.model
    
    # Compile model
    model.compile(
        optimizer=tf.keras.optimizers.Adam(learning_rate=LEARNING_RATE),
        loss='sparse_categorical_crossentropy',
        metrics=['accuracy']
    )
    
    # Setup callbacks
    checkpoint_path = classifier.model_path
    os.makedirs(os.path.dirname(checkpoint_path), exist_ok=True)
    
    callbacks = [
        ModelCheckpoint(
            checkpoint_path,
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
            patience=5,
            min_lr=1e-7,
            verbose=1
        )
    ]
    
    # Train the model
    print("\n🚀 Starting training...")
    print(f"   Epochs: {EPOCHS}")
    print(f"   Batch size: {BATCH_SIZE}")
    print(f"   Learning rate: {LEARNING_RATE}")
    
    history = model.fit(
        train_gen,
        steps_per_epoch=len(X_train) // BATCH_SIZE,
        epochs=EPOCHS,
        validation_data=val_gen,
        validation_steps=len(X_val) // BATCH_SIZE,
        callbacks=callbacks,
        verbose=1
    )
    
    # Evaluate on validation set
    print("\n📊 Final Evaluation:")
    val_loss, val_acc = model.evaluate(val_gen, verbose=0)
    print(f"   Validation Loss: {val_loss:.4f}")
    print(f"   Validation Accuracy: {val_acc:.4f}")
    
    # Save final model
    model.save(checkpoint_path)
    print(f"\n💾 Model saved to: {checkpoint_path}")
    
    # Plot training history
    plot_history(history)
    
    print("\n✅ Training complete!")
    return history


def plot_history(history):
    """Plot training history"""
    try:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 4))
        
        # Accuracy plot
        ax1.plot(history.history['accuracy'], label='Train')
        ax1.plot(history.history['val_accuracy'], label='Validation')
        ax1.set_title('Model Accuracy')
        ax1.set_xlabel('Epoch')
        ax1.set_ylabel('Accuracy')
        ax1.legend()
        ax1.grid(True)
        
        # Loss plot
        ax2.plot(history.history['loss'], label='Train')
        ax2.plot(history.history['val_loss'], label='Validation')
        ax2.set_title('Model Loss')
        ax2.set_xlabel('Epoch')
        ax2.set_ylabel('Loss')
        ax2.legend()
        ax2.grid(True)
        
        plt.tight_layout()
        
        # Save plot
        plot_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'training_history.png')
        plt.savefig(plot_path)
        print(f"📈 Training history plot saved to: {plot_path}")
        plt.close()
    except Exception as e:
        print(f"⚠️  Could not plot history: {e}")


if __name__ == "__main__":
    # Check TensorFlow GPU availability
    print(f"🔧 TensorFlow version: {tf.__version__}")
    print(f"💻 GPU Available: {tf.config.list_physical_devices('GPU')}")
    
    # Train the model
    train_model()
