#!/usr/bin/env python3
"""
Test the intelligent metadata generation system
"""

from metadata_generator import IntelligentMetadataGenerator
import os
import json

def test_intelligent_metadata():
    print("🧠 Testing Intelligent Metadata Generation")
    print("=" * 60)
    
    # Initialize the generator
    generator = IntelligentMetadataGenerator()
    
    # Test with existing images in dataset
    dataset_path = "dataset"
    if not os.path.exists(dataset_path):
        print("❌ Dataset folder not found")
        return
    
    image_files = [f for f in os.listdir(dataset_path) 
                   if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.tiff'))]
    
    if not image_files:
        print("❌ No images found in dataset")
        return
    
    print(f"✅ Found {len(image_files)} images to analyze")
    
    # Test metadata generation on first few images
    for i, image_file in enumerate(image_files[:3]):
        image_path = os.path.join(dataset_path, image_file)
        
        print(f"\n{i+1}️⃣ Analyzing: {image_file}")
        print("-" * 40)
        
        try:
            # Generate metadata
            metadata = generator.generate_comprehensive_metadata(image_path, image_file)
            
            # Display key metadata
            print(f"📝 Caption: {metadata.get('caption', 'N/A')}")
            print(f"🏷️ Category: {metadata.get('category', 'N/A')}")
            print(f"🔖 Tags: {', '.join(metadata.get('tags', [])[:8])}")
            print(f"🎨 Colors: {', '.join(metadata.get('colors', []))}")
            print(f"🌅 Time of Day: {metadata.get('time_of_day', 'N/A')}")
            print(f"🌤️ Weather: {metadata.get('weather', 'N/A')}")
            print(f"📍 Location: {metadata.get('location_type', 'N/A')}")
            print(f"😊 Mood: {metadata.get('mood', 'N/A')}")
            print(f"🔍 Keywords: {', '.join(metadata.get('keywords', [])[:10])}")
            
            # Show objects and activities if detected
            if metadata.get('objects'):
                print(f"🎯 Objects: {', '.join(metadata['objects'])}")
            if metadata.get('activities'):
                print(f"🏃 Activities: {', '.join(metadata['activities'])}")
            
        except Exception as e:
            print(f"❌ Error generating metadata: {e}")
    
    print(f"\n🎉 Intelligent metadata generation test completed!")
    print(f"\n💡 Benefits of this system:")
    print(f"   • Automatic caption generation using BLIP AI")
    print(f"   • Smart categorization based on image content")
    print(f"   • Comprehensive tagging for better searchability")
    print(f"   • Color and visual property analysis")
    print(f"   • Scene understanding (time, weather, mood)")
    print(f"   • Object and activity detection")
    print(f"   • Enhanced search keywords generation")
    print(f"   • Improved text search performance")

if __name__ == "__main__":
    test_intelligent_metadata()