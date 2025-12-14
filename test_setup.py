#!/usr/bin/env python3
"""
Test script to verify the image search engine setup
"""

import os
import sys

def check_requirements():
    """Check if all required files exist"""
    required_files = [
        'app.py',
        'search_engine.py', 
        'index_builder.py',
        'utils/clip_utils.py',
        'requirements.txt'
    ]
    
    missing_files = []
    for file in required_files:
        if not os.path.exists(file):
            missing_files.append(file)
    
    if missing_files:
        print("❌ Missing required files:")
        for file in missing_files:
            print(f"  - {file}")
        return False
    else:
        print("✅ All required files present")
        return True

def check_dependencies():
    """Check if required Python packages are installed"""
    required_packages = [
        'streamlit',
        'sentence_transformers', 
        'faiss',
        'PIL',
        'numpy'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            if package == 'PIL':
                import PIL
            elif package == 'faiss':
                import faiss
            else:
                __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"  - {package}")
        print("\nInstall with: pip install -r requirements.txt")
        return False
    else:
        print("✅ All required packages installed")
        return True

def check_dataset():
    """Check if dataset folder has images"""
    if not os.path.exists('dataset'):
        print("❌ Dataset folder not found")
        return False
    
    image_files = [f for f in os.listdir('dataset') if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
    
    if not image_files:
        print("❌ No images found in dataset folder")
        print("Run: python download_sample_images.py")
        return False
    else:
        print(f"✅ Found {len(image_files)} images in dataset")
        return True

def check_index():
    """Check if FAISS index files exist"""
    index_files = ['faiss_index/image_index.faiss', 'faiss_index/image_paths.pkl']
    
    missing_index = []
    for file in index_files:
        if not os.path.exists(file):
            missing_index.append(file)
    
    if missing_index:
        print("❌ Missing index files:")
        for file in missing_index:
            print(f"  - {file}")
        print("Run: python index_builder.py")
        return False
    else:
        print("✅ Search index files found")
        return True

def main():
    print("🔍 Testing Image Search Engine Setup\n")
    
    all_good = True
    
    all_good &= check_requirements()
    all_good &= check_dependencies() 
    all_good &= check_dataset()
    all_good &= check_index()
    
    print("\n" + "="*50)
    
    if all_good:
        print("🎉 Everything looks good! You can run:")
        print("   streamlit run app.py")
    else:
        print("❌ Some issues found. Please fix them and try again.")
        print("   Or run: python setup.py")

if __name__ == "__main__":
    main()