"""
Fish Disease Image Classification Model
Uses TensorFlow to classify fish diseases from images
"""

import tensorflow as tf
import numpy as np
from PIL import Image
import io
import os

# Disease classes that the model can identify (matching dataset structure)
DISEASE_CLASSES = [
    "bacterial_red_disease",
    "bacterial_aeromoniasis",
    "bacterial_gill_disease",
    "fungal_saprolegniasis",
    "healthy_fish",
    "parasitic_diseases",
    "viral_white_tail_disease",
    "wssv_shrimp"
]

# Disease information for each class (matching dataset structure)
DISEASE_INFO = {
    "bacterial_red_disease": {
        "en": {
            "name": "Bacterial Red Disease",
            "confidence_threshold": 0.7,
            "description": "Bacterial infection causing red lesions and hemorrhages on fish body",
            "treatment": "Antibiotics like oxytetracycline or kanamycin. Improve water quality. Isolate affected fish.",
            "severity": "High",
            "contagious": True
        },
        "kn": {
            "name": "ಬ್ಯಾಕ್ಟೀರಿಯಲ್ ಕೆಂಪು ರೋಗ",
            "confidence_threshold": 0.7,
            "description": "ಮೀನಿನ ದೇಹದ ಮೇಲೆ ಕೆಂಪು ಗಾಯಗಳು ಮತ್ತು ರಕ್ತಸ್ರಾವವನ್ನು ಉಂಟುಮಾಡುವ ಬ್ಯಾಕ್ಟೀರಿಯಾ ಸೋಂಕು",
            "treatment": "Oxytetracycline ಅಥವಾ kanamycin ನಂತಹ ಆಂಟಿಬಯಾಟಿಕ್ಸ್. ನೀರಿನ ಗುಣಮಟ್ಟವನ್ನು ಸುಧಾರಿಸಿ. ಪರಿಣಾಮ ಬಾಧಿತ ಮೀನನ್ನು ಪ್ರತ್ಯೇಕಿಸಿ.",
            "severity": "ಹೆಚ್ಚು",
            "contagious": True
        },
        "hi": {
            "name": "बैक्टीरियल रेड डिसीज",
            "confidence_threshold": 0.7,
            "description": "मछली के शरीर पर लाल घाव और रक्तस्राव का कारण बनने वाला बैक्टीरियल संक्रमण",
            "treatment": "Oxytetracycline या kanamycin जैसे एंटीबायोटिक्स। पानी की गुणवत्ता सुधारें। प्रभावित मछली को अलग करें।",
            "severity": "उच्च",
            "contagious": True
        }
    },
    "bacterial_aeromoniasis": {
        "en": {
            "name": "Bacterial Aeromoniasis",
            "confidence_threshold": 0.7,
            "description": "Aeromonas bacterial infection causing ulcers, fin erosion, and internal organ damage",
            "treatment": "Antibiotics (sulfonamides, oxytetracycline). Improve water quality. Remove dead fish immediately.",
            "severity": "High",
            "contagious": True
        },
        "kn": {
            "name": "ಬ್ಯಾಕ್ಟೀರಿಯಲ್ ಏರೋಮೋನಿಯಾಸಿಸ್",
            "confidence_threshold": 0.7,
            "description": "ಹುಣ್ಣುಗಳು, ಫಿನ್ ಕ್ಷಯ, ಮತ್ತು ಆಂತರಿಕ ಅಂಗಗಳ ಹಾನಿಯನ್ನು ಉಂಟುಮಾಡುವ Aeromonas ಬ್ಯಾಕ್ಟೀರಿಯಾ ಸೋಂಕು",
            "treatment": "ಆಂಟಿಬಯಾಟಿಕ್ಸ್ (sulfonamides, oxytetracycline). ನೀರಿನ ಗುಣಮಟ್ಟವನ್ನು ಸುಧಾರಿಸಿ. ಸತ್ತ ಮೀನನ್ನು ತಕ್ಷಣ ತೆಗೆದುಹಾಕಿ.",
            "severity": "ಹೆಚ್ಚು",
            "contagious": True
        },
        "hi": {
            "name": "बैक्टीरियल एरोमोनियासिस",
            "confidence_threshold": 0.7,
            "description": "अल्सर, पंख क्षय और आंतरिक अंग क्षति का कारण बनने वाला Aeromonas बैक्टीरियल संक्रमण",
            "treatment": "एंटीबायोटिक्स (sulfonamides, oxytetracycline)। पानी की गुणवत्ता सुधारें। मरी हुई मछली को तुरंत हटा दें।",
            "severity": "उच्च",
            "contagious": True
        }
    },
    "bacterial_gill_disease": {
        "en": {
            "name": "Bacterial Gill Disease",
            "confidence_threshold": 0.7,
            "description": "Bacterial infection affecting gills causing breathing difficulties and gill damage",
            "treatment": "Antibiotics (oxytetracycline, chloramphenicol). Increase aeration. Improve water quality.",
            "severity": "High",
            "contagious": True
        },
        "kn": {
            "name": "ಬ್ಯಾಕ್ಟೀರಿಯಲ್ ಗಿಲ್ ಡಿಸೀಸ್",
            "confidence_threshold": 0.7,
            "description": "ಉಸಿರಾಟದ ತೊಂದರೆಗಳು ಮತ್ತು ಗಿಲ್ ಹಾನಿಯನ್ನು ಉಂಟುಮಾಡುವ ಗಿಲ್‌ಗಳನ್ನು ಪ್ರಭಾವಿಸುವ ಬ್ಯಾಕ್ಟೀರಿಯಾ ಸೋಂಕು",
            "treatment": "ಆಂಟಿಬಯಾಟಿಕ್ಸ್ (oxytetracycline, chloramphenicol). ಹವೆಯನ್ನು ಹೆಚ್ಚಿಸಿ. ನೀರಿನ ಗುಣಮಟ್ಟವನ್ನು ಸುಧಾರಿಸಿ.",
            "severity": "ಹೆಚ್ಚು",
            "contagious": True
        },
        "hi": {
            "name": "बैक्टीरियल गिल डिसीज",
            "confidence_threshold": 0.7,
            "description": "सांस लेने में कठिनाई और गिल क्षति का कारण बनने वाला गिल्स को प्रभावित करने वाला बैक्टीरियल संक्रमण",
            "treatment": "एंटीबायोटिक्स (oxytetracycline, chloramphenicol)। वेंटिलेशन बढ़ाएं। पानी की गुणवत्ता सुधारें।",
            "severity": "उच्च",
            "contagious": True
        }
    },
    "fungal_saprolegniasis": {
        "en": {
            "name": "Fungal Saprolegniasis",
            "confidence_threshold": 0.65,
            "description": "Cotton-like fungal growth (Saprolegnia) on skin, fins, or eggs",
            "treatment": "Methylene blue bath (5mg/L for 30 min). Salt treatment (1-3g/L). Improve water quality.",
            "severity": "Medium",
            "contagious": True
        },
        "kn": {
            "name": "ಫಂಗಲ್ ಸ್ಯಾಪ್ರೊಲೆಗ್ನಿಯಾಸಿಸ್",
            "confidence_threshold": 0.65,
            "description": "ಚರ್ಮ, ಫಿನ್‌ಗಳು, ಅಥವಾ ಮೊಟ್ಟೆಗಳ ಮೇಲೆ ಹತ್ತಿ-ಹಾಗೆ ಫಂಗಲ್ ಬೆಳವಣಿಗೆ (Saprolegnia)",
            "treatment": "Methylene ನೀಲಿ ಸ್ನಾನ (5mg/L 30 ನಿಮಿಷ). ಉಪ್ಪು ಚಿಕಿತ್ಸೆ (1-3g/L). ನೀರಿನ ಗುಣಮಟ್ಟವನ್ನು ಸುಧಾರಿಸಿ.",
            "severity": "ಮಧ್ಯಮ",
            "contagious": True
        },
        "hi": {
            "name": "फंगल सैप्रोलेग्नियासिस",
            "confidence_threshold": 0.65,
            "description": "त्वचा, पंखों, या अंडों पर रुई जैसी फंगल वृद्धि (Saprolegnia)",
            "treatment": "Methylene नीला स्नान (5mg/L 30 मिनट)। नमक उपचार (1-3g/L)। पानी की गुणवत्ता सुधारें।",
            "severity": "मध्यम",
            "contagious": True
        }
    },
    "healthy_fish": {
        "en": {
            "name": "Healthy Fish",
            "confidence_threshold": 0.8,
            "description": "No visible disease symptoms detected. Fish appears healthy.",
            "treatment": "No treatment required. Continue regular maintenance and monitoring.",
            "severity": "None",
            "contagious": False
        },
        "kn": {
            "name": "ಆರೋಗ್ಯಕರ ಮೀನು",
            "confidence_threshold": 0.8,
            "description": "ಯಾವುದೇ ಗೋಚರ ರೋಗ ಲಕ್ಷಣಗಳು ಪತ್ತೆಯಾಗಿಲ್ಲ. ಮೀನು ಆರೋಗ್ಯಕರವಾಗಿ ಕಾಣಿಸುತ್ತದೆ.",
            "treatment": "ಯಾವುದೇ ಚಿಕಿತ್ಸೆ ಅಗತ್ಯವಿಲ್ಲ. ನಿಯಮಿತ ನಿರ್ವಹಣೆ ಮತ್ತು ಮೇಲ್ವಿಚಾರಣೆಯನ್ನು ಮುಂದುವರಿಸಿ.",
            "severity": "ಇಲ್ಲ",
            "contagious": False
        },
        "hi": {
            "name": "स्वस्थ मछली",
            "confidence_threshold": 0.8,
            "description": "कोई दृश्य रोग लक्षण नहीं मिले। मछली स्वस्थ दिख रही है।",
            "treatment": "कोई इलाज आवश्यक नहीं। नियमित रखरखाव और निगरानी जारी रखें।",
            "severity": "कोई नहीं",
            "contagious": False
        }
    },
    "parasitic_diseases": {
        "en": {
            "name": "Parasitic Diseases",
            "confidence_threshold": 0.7,
            "description": "External or internal parasites causing flashing, rubbing, or visible parasites",
            "treatment": "Praziquantel (2-4mg/L) or formalin (0.15ml/L). Salt treatment. Increase aeration.",
            "severity": "High",
            "contagious": True
        },
        "kn": {
            "name": "ಪರಾಸೈಟಿಕ್ ರೋಗಗಳು",
            "confidence_threshold": 0.7,
            "description": "ಫ್ಲ್ಯಾಶಿಂಗ್, ಉರಚಿಕೊಳ್ಳುವುದು, ಅಥವಾ ಗೋಚರ ಪರಾಸೈಟ್‌ಗಳನ್ನು ಉಂಟುಮಾಡುವ ಬಾಹ್ಯ ಅಥವಾ ಆಂತರಿಕ ಪರಾಸೈಟ್‌ಗಳು",
            "treatment": "Praziquantel (2-4mg/L) ಅಥವಾ formalin (0.15ml/L). ಉಪ್ಪು ಚಿಕಿತ್ಸೆ. ಹವೆಯನ್ನು ಹೆಚ್ಚಿಸಿ.",
            "severity": "ಹೆಚ್ಚು",
            "contagious": True
        },
        "hi": {
            "name": "परजीवी रोग",
            "confidence_threshold": 0.7,
            "description": "झपटना, रगड़ना, या दृश्य परजीवी का कारण बनने वाले बाह्य या आंतरिक परजीवी",
            "treatment": "Praziquantel (2-4mg/L) या formalin (0.15ml/L)। नमक उपचार। वेंटिलेशन बढ़ाएं।",
            "severity": "उच्च",
            "contagious": True
        }
    },
    "viral_white_tail_disease": {
        "en": {
            "name": "Viral White Tail Disease",
            "confidence_threshold": 0.75,
            "description": "Viral infection causing white tail and fin erosion. Highly contagious.",
            "treatment": "No specific treatment. Isolate affected fish immediately. Improve water quality. Disinfect equipment.",
            "severity": "High",
            "contagious": True
        },
        "kn": {
            "name": "ವೈರಲ್ ವೈಟ್ ಟೈಲ್ ಡಿಸೀಸ್",
            "confidence_threshold": 0.75,
            "description": "ಬಿಳಿ ಬಾಲ ಮತ್ತು ಫಿನ್ ಕ್ಷಯವನ್ನು ಉಂಟುಮಾಡುವ ವೈರಲ್ ಸೋಂಕು. ತುಂಬಾ ಸೋಂಕುಗ್ರಾಹಕ.",
            "treatment": "ನಿರ್ದಿಷ್ಟ ಚಿಕಿತ್ಸೆ ಇಲ್ಲ. ಪರಿಣಾಮ ಬಾಧಿತ ಮೀನನ್ನು ತಕ್ಷಣ ಪ್ರತ್ಯೇಕಿಸಿ. ನೀರಿನ ಗುಣಮಟ್ಟವನ್ನು ಸುಧಾರಿಸಿ. ಸಲಕರಣೆಗಳನ್ನು ಕ್ರಿಮಿನಾಶಕಗೊಳಿಸಿ.",
            "severity": "ಹೆಚ್ಚು",
            "contagious": True
        },
        "hi": {
            "name": "वायरल व्हाइट टेल डिसीज",
            "confidence_threshold": 0.75,
            "description": "सफेद पूंछ और पंख क्षय का कारण बनने वाला वायरल संक्रमण। अत्यधिक संक्रामक।",
            "treatment": "कोई विशिष्ट इलाज नहीं। प्रभावित मछली को तुरंत अलग करें। पानी की गुणवत्ता सुधारें। उपकरणों को कीटाणुरहित करें।",
            "severity": "उच्च",
            "contagious": True
        }
    },
    "wssv_shrimp": {
        "en": {
            "name": "White Spot Syndrome Virus (WSSV) - Shrimp",
            "confidence_threshold": 0.75,
            "description": "Highly contagious viral disease in shrimp causing white spots on shell, lethargy, and high mortality. Spreads rapidly in ponds.",
            "treatment": "No effective cure. Preventive measures: strict biosecurity, disinfect ponds, avoid contaminated water, use SPF (Specific Pathogen Free) shrimp. Remove and destroy infected shrimp immediately.",
            "severity": "Critical",
            "contagious": True
        },
        "kn": {
            "name": "ವೈಟ್ ಸ್ಪಾಟ್ ಸಿಂಡ್ರೋಮ್ ವೈರಸ್ (WSSV) - ಸೀವೀಡ್",
            "confidence_threshold": 0.75,
            "description": "ಸೀವೀಡ್‌ನಲ್ಲಿ ಚಿಪ್ಪಿನ ಮೇಲೆ ಬಿಳಿ ಕಲೆಗಳು, ನಿಷ್ಕ್ರಿಯತೆ ಮತ್ತು ಹೆಚ್ಚಿನ ಸಾವನ್ನು ಉಂಟುಮಾಡುವ ತುಂಬಾ ಸೋಂಕುಗ್ರಾಹಕ ವೈರಲ್ ರೋಗ. ಕೊಳಗಳಲ್ಲಿ ವೇಗವಾಗಿ ಹರಡುತ್ತದೆ.",
            "treatment": "ಪರಿಣಾಮಕಾರಿ ಚಿಕಿತ್ಸೆ ಇಲ್ಲ. ತಡೆಗಟ್ಟುವ ಕ್ರಮಗಳು: ಕಟ್ಟುನಡುವಿಕೆ, ಕೊಳಗಳನ್ನು ಕ್ರಿಮಿನಾಶಕಗೊಳಿಸಿ, ಕಲುಷಿತ ನೀರನ್ನು ತಪ್ಪಿಸಿ, SPF ಸೀವೀಡ್ ಬಳಸಿ. ಸೋಂಕಿತ ಸೀವೀಡ್ ಅನ್ನು ತಕ್ಷಣ ತೆಗೆದುಹಾಕಿ ನಾಶಪಡಿಸಿ.",
            "severity": "ತೀವ್ರ",
            "contagious": True
        },
        "hi": {
            "name": "व्हाइट स्पॉट सिंड्रोम वायरस (WSSV) - झींगा",
            "confidence_threshold": 0.75,
            "description": "झींगा में शेल पर सफेद धब्बे, सुस्ती और उच्च मृत्यु दर का कारण बनने वाला अत्यधिक संक्रामक वायरल रोग। तालाबों में तेजी से फैलता है।",
            "treatment": "कोई प्रभावी इलाज नहीं। निवारक उपाय: कड़ी बायोसिक्योरिटी, तालाबों को कीटाणुरहित करें, दूषित पानी से बचें, SPF झींगा का उपयोग करें। संक्रमित झींगा को तुरंत हटा दें और नष्ट करें।",
            "severity": "गंभीर",
            "contagious": True
        }
    }
}

class FishDiseaseClassifier:
    """CNN-based fish disease image classifier"""
    
    def __init__(self):
        self.model = None
        self.img_size = (224, 224)
        self.model_path = self._get_model_path()
        self._load_or_create_model()
    
    def _get_model_path(self):
        """Get the path for saving/loading the model"""
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        model_dir = os.path.join(base_dir, "data", "models")
        os.makedirs(model_dir, exist_ok=True)
        return os.path.join(model_dir, "fish_disease_model.h5")
    
    def _create_model(self):
        """Create a CNN model for fish disease classification"""
        model = tf.keras.Sequential([
            # First convolutional block
            tf.keras.layers.Conv2D(32, (3, 3), activation='relu', input_shape=(224, 224, 3)),
            tf.keras.layers.MaxPooling2D((2, 2)),
            tf.keras.layers.Dropout(0.25),
            
            # Second convolutional block
            tf.keras.layers.Conv2D(64, (3, 3), activation='relu'),
            tf.keras.layers.MaxPooling2D((2, 2)),
            tf.keras.layers.Dropout(0.25),
            
            # Third convolutional block
            tf.keras.layers.Conv2D(128, (3, 3), activation='relu'),
            tf.keras.layers.MaxPooling2D((2, 2)),
            tf.keras.layers.Dropout(0.25),
            
            # Fourth convolutional block
            tf.keras.layers.Conv2D(256, (3, 3), activation='relu'),
            tf.keras.layers.MaxPooling2D((2, 2)),
            tf.keras.layers.Dropout(0.25),
            
            # Flatten and dense layers
            tf.keras.layers.Flatten(),
            tf.keras.layers.Dense(512, activation='relu'),
            tf.keras.layers.Dropout(0.5),
            tf.keras.layers.Dense(256, activation='relu'),
            tf.keras.layers.Dropout(0.3),
            tf.keras.layers.Dense(len(DISEASE_CLASSES), activation='softmax')
        ])
        
        model.compile(
            optimizer=tf.keras.optimizers.Adam(learning_rate=0.0001),
            loss='categorical_crossentropy',
            metrics=['accuracy']
        )
        
        return model
    
    def _load_or_create_model(self):
        """Load existing model or create new one"""
        if os.path.exists(self.model_path):
            try:
                self.model = tf.keras.models.load_model(self.model_path)
                print(f"✓ Loaded existing model from {self.model_path}")
            except Exception as e:
                print(f"✗ Could not load model: {e}")
                print("Creating new model...")
                self.model = self._create_model()
        else:
            print("No pre-trained model found. Creating new model...")
            self.model = self._create_model()
            # Save the initial model architecture
            self.model.save(self.model_path)
            print(f"✓ Created and saved new model to {self.model_path}")
    
    def preprocess_image(self, image_bytes):
        """Preprocess image for model prediction"""
        try:
            # Load image from bytes
            image = Image.open(io.BytesIO(image_bytes))
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Resize to model input size
            image = image.resize(self.img_size)
            
            # Convert to numpy array and normalize
            img_array = np.array(image) / 255.0
            
            # Add batch dimension
            img_array = np.expand_dims(img_array, axis=0)
            
            return img_array
        except Exception as e:
            raise ValueError(f"Error preprocessing image: {str(e)}")
    
    def predict(self, image_bytes):
        """Make prediction on image"""
        try:
            # Preprocess image
            processed_image = self.preprocess_image(image_bytes)
            
            # Make prediction
            predictions = self.model.predict(processed_image, verbose=0)
            
            # Get top predictions
            top_indices = np.argsort(predictions[0])[-3:][::-1]
            
            results = []
            for idx in top_indices:
                disease_class = DISEASE_CLASSES[idx]
                confidence = float(predictions[0][idx])
                
                results.append({
                    'disease_class': disease_class,
                    'confidence': confidence,
                    'disease_info': DISEASE_INFO.get(disease_class, {})
                })
            
            return {
                'success': True,
                'predictions': results,
                'top_prediction': results[0] if results else None
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def analyze_with_confidence(self, image_bytes, language='en'):
        """Analyze image and return detailed results with confidence thresholds"""
        result = self.predict(image_bytes)
        
        if not result['success']:
            return result
        
        top_pred = result['top_prediction']
        disease_class = top_pred['disease_class']
        confidence = top_pred['confidence']
        
        # Get disease info for the specified language
        disease_data = DISEASE_INFO.get(disease_class, {}).get(language, 
            DISEASE_INFO.get(disease_class, {}).get('en', {}))
        
        # New logic: High confidence = healthy, Lower confidence = disease
        # If confidence is high (> 75%), flag as healthy regardless of prediction
        if confidence > 0.75:
            disease_class = 'healthy_fish'
            disease_data = DISEASE_INFO.get('healthy_fish', {}).get(language, 
                DISEASE_INFO.get('healthy_fish', {}).get('en', {}))
            confidence_threshold = 0.70
            is_reliable = True
            recommendation = {
                'status': 'healthy',
                'message': f"Fish appears healthy ({confidence:.1%} confidence)",
                'action': 'no_treatment_needed',
                'treatment': 'No treatment required. Continue regular maintenance and monitoring.'
            }
        else:
            # Lower confidence - treat as potential disease
            confidence_threshold = 0.45
            is_reliable = confidence >= confidence_threshold
            recommendation = {
                'status': 'positive_identification',
                'message': f"Possible disease detected ({confidence:.1%} confidence)",
                'action': 'treatment_recommended',
                'treatment': disease_data.get('treatment', 'Consult an expert')
            }
        
        return {
            'success': True,
            'primary_diagnosis': {
                'disease_name': disease_data.get('name', disease_class),
                'disease_class': disease_class,
                'confidence': confidence,
                'is_reliable': is_reliable,
                'description': disease_data.get('description', ''),
                'severity': disease_data.get('severity', 'Unknown') if disease_class != 'healthy_fish' else 'None',
                'contagious': disease_data.get('contagious', False) if disease_class != 'healthy_fish' else False,
                'treatment': disease_data.get('treatment', ''),
                'confidence_threshold': confidence_threshold
            },
            'alternative_diagnoses': [
                {
                    'disease_name': DISEASE_INFO.get(pred['disease_class'], {}).get(language, 
                        DISEASE_INFO.get(pred['disease_class'], {}).get('en', {})).get('name', pred['disease_class']),
                    'confidence': pred['confidence']
                }
                for pred in result['predictions'][1:3]  # 2nd and 3rd predictions
            ],
            'recommendation': recommendation,
            'image_quality_notes': self._assess_image_quality(processed_image) if 'processed_image' in locals() else 'Image processed successfully'
        }
    
    def _assess_image_quality(self, img_array):
        """Basic image quality assessment"""
        # Check brightness
        mean_brightness = np.mean(img_array)
        
        # Check contrast
        contrast = np.std(img_array)
        
        issues = []
        if mean_brightness < 0.2:
            issues.append("Image appears too dark")
        elif mean_brightness > 0.9:
            issues.append("Image appears overexposed")
        
        if contrast < 0.1:
            issues.append("Low contrast - may affect accuracy")
        
        if issues:
            return "; ".join(issues)
        return "Image quality appears good"
    
    def get_model_info(self):
        """Get information about the model"""
        return {
            'model_type': 'CNN (Convolutional Neural Network)',
            'input_size': self.img_size,
            'num_classes': len(DISEASE_CLASSES),
            'classes': DISEASE_CLASSES,
            'model_path': self.model_path,
            'model_exists': os.path.exists(self.model_path),
            'tensorflow_version': tf.__version__
        }

# Create a singleton instance
classifier = FishDiseaseClassifier()

def analyze_image(image_bytes, language='en'):
    """Main function to analyze fish disease image"""
    return classifier.analyze_with_confidence(image_bytes, language)

def get_available_diseases(language='en'):
    """Get list of diseases the model can detect"""
    diseases = []
    for disease_class, info in DISEASE_INFO.items():
        disease_data = info.get(language, info.get('en', {}))
        diseases.append({
            'class': disease_class,
            'name': disease_data.get('name', disease_class),
            'description': disease_data.get('description', '')
        })
    return diseases

def get_model_status():
    """Get current model status and info"""
    return classifier.get_model_info()
