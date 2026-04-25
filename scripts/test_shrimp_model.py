"""Test script to verify the retrained model with shrimp WSSV detection"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app.ml_model import FishDiseaseClassifier, DISEASE_CLASSES, DISEASE_INFO
from PIL import Image
import numpy as np

def test_model():
    print("=" * 60)
    print("🐟 TESTING RETRAINED MODEL WITH SHRIMP WSSV")
    print("=" * 60)
    
    # Initialize classifier
    classifier = FishDiseaseClassifier()
    
    # Check disease classes
    print(f"\n📋 Disease Classes ({len(DISEASE_CLASSES)}):")
    for i, cls in enumerate(DISEASE_CLASSES):
        print(f"   {i}. {cls}")
    
    # Check if WSSV is included
    if "wssv_shrimp" in DISEASE_CLASSES:
        print("\n✅ WSSV shrimp class is included in the model")
        
        # Get WSSV info
        wssv_info = DISEASE_INFO.get("wssv_shrimp", {})
        if wssv_info:
            print("\n📋 WSSV Disease Information:")
            print(f"   Name (EN): {wssv_info.get('en', {}).get('name')}")
            print(f"   Severity: {wssv_info.get('en', {}).get('severity')}")
            print(f"   Contagious: {wssv_info.get('en', {}).get('contagious')}")
            print(f"   Confidence Threshold: {wssv_info.get('en', {}).get('confidence_threshold')}")
    else:
        print("\n❌ WSSV shrimp class is NOT included in the model")
    
    # Test with a sample shrimp image if available
    shrimp_dataset_path = r"c:\Users\atroc\CascadeProjects\aquaculture-advisory-system\archive-1\archive\Augmented_shrimp\WSSV"
    if os.path.exists(shrimp_dataset_path):
        print(f"\n📸 Testing with sample shrimp image from: {shrimp_dataset_path}")
        
        # Get first image
        import glob
        image_files = glob.glob(os.path.join(shrimp_dataset_path, "*.jpg"))
        if image_files:
            test_image = image_files[0]
            print(f"   Using: {os.path.basename(test_image)}")
            
            try:
                # Load and test image
                with open(test_image, 'rb') as f:
                    image_bytes = f.read()
                
                result = classifier.predict(image_bytes, language='en')
                
                print(f"\n🔍 Prediction Results:")
                print(f"   Detected Disease: {result.get('disease')}")
                print(f"   Confidence: {result.get('confidence', 0):.2%}")
                print(f"   Confidence Threshold: {result.get('confidence_threshold', 0):.2%}")
                print(f"   Is Confident: {result.get('is_confident', False)}")
                
                if result.get('disease_info'):
                    print(f"\n   Disease Name: {result.get('disease_info', {}).get('name')}")
                    print(f"   Severity: {result.get('disease_info', {}).get('severity')}")
                
            except Exception as e:
                print(f"   ❌ Error testing image: {e}")
        else:
            print("   ⚠️  No images found in WSSV folder")
    else:
        print(f"\n⚠️  Shrimp dataset path not found: {shrimp_dataset_path}")
    
    print("\n✅ Model testing complete!")

if __name__ == "__main__":
    test_model()
