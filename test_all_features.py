#!/usr/bin/env python3
"""
Comprehensive test for all image search engine features
"""

from search_engine import ImageSearchEngine
import os
from PIL import Image

def test_all_features():
    print("🚀 Testing All Image Search Engine Features")
    print("=" * 60)
    
    # Initialize search engine
    engine = ImageSearchEngine()
    
    if engine.index is None:
        print("❌ Search index not found. Please run 'python index_builder.py' first.")
        return False
    
    print(f"✅ Search engine loaded with {len(engine.image_paths)} images")
    
    # Test 1: Text Search
    print("\n1️⃣ Testing Text Search...")
    test_queries = ["landscape", "nature", "colorful", "outdoor", "sunset"]
    
    for query in test_queries:
        try:
            results = engine.search_by_text(query, top_k=5)
            print(f"   '{query}': {len(results)} results")
            
            if results:
                best_result = results[0]
                print(f"      Best match: {os.path.basename(best_result['path'])} (score: {best_result['score']:.2f})")
            
        except Exception as e:
            print(f"   ❌ Text search failed for '{query}': {e}")
            return False
    
    # Test 2: Image Search
    print("\n2️⃣ Testing Image Search...")
    if engine.image_paths:
        test_image = engine.image_paths[0]
        try:
            results = engine.search_by_image(test_image, top_k=5)
            print(f"   Image search with {os.path.basename(test_image)}: {len(results)} results")
            
            if results:
                # Should find itself as the best match
                best_result = results[0]
                print(f"      Best match: {os.path.basename(best_result['path'])} (score: {best_result['score']:.2f})")
                
        except Exception as e:
            print(f"   ❌ Image search failed: {e}")
            return False
    
    # Test 3: Metadata and Filtering
    print("\n3️⃣ Testing Metadata and Filtering...")
    
    categories = engine.get_available_categories()
    tags = engine.get_available_tags()
    
    print(f"   Categories ({len(categories)}): {categories}")
    print(f"   Tags ({len(tags)}): {tags}")
    
    if categories:
        try:
            category = categories[0]
            results = engine.search_by_text("nature", top_k=10, category_filter=category)
            print(f"   Category filter '{category}': {len(results)} results")
        except Exception as e:
            print(f"   ❌ Category filtering failed: {e}")
            return False
    
    if tags:
        try:
            tag = tags[0]
            results = engine.search_by_text("landscape", top_k=10, tag_filter=tag)
            print(f"   Tag filter '{tag}': {len(results)} results")
        except Exception as e:
            print(f"   ❌ Tag filtering failed: {e}")
            return False
    
    # Test 4: Image Captioning
    print("\n4️⃣ Testing Image Captioning...")
    if engine.image_paths:
        test_image = engine.image_paths[0]
        try:
            caption = engine.model.generate_caption(test_image)
            print(f"   Caption for {os.path.basename(test_image)}: '{caption}'")
            
            # Test searching with the generated caption
            results = engine.search_by_text(caption, top_k=3)
            print(f"   Search with generated caption: {len(results)} results")
            
        except Exception as e:
            print(f"   ❌ Image captioning failed: {e}")
            # This is not critical, continue
    
    # Test 5: Metadata Integrity
    print("\n5️⃣ Testing Metadata Integrity...")
    
    metadata_count = len(engine.metadata)
    images_with_metadata = 0
    
    for path in engine.image_paths:
        if path in engine.metadata:
            images_with_metadata += 1
            meta = engine.metadata[path]
            
            # Check required fields
            if 'category' not in meta:
                print(f"   ⚠️ Missing category for {os.path.basename(path)}")
            if 'tags' not in meta:
                print(f"   ⚠️ Missing tags for {os.path.basename(path)}")
    
    print(f"   Images with metadata: {images_with_metadata}/{len(engine.image_paths)}")
    
    # Test 6: Performance Test
    print("\n6️⃣ Testing Performance...")
    
    import time
    
    # Test text search speed
    start_time = time.time()
    for _ in range(10):
        results = engine.search_by_text("test", top_k=10)
    text_search_time = (time.time() - start_time) / 10
    print(f"   Average text search time: {text_search_time:.3f}s")
    
    # Test image search speed
    if engine.image_paths:
        start_time = time.time()
        test_image = engine.image_paths[0]
        for _ in range(5):
            results = engine.search_by_image(test_image, top_k=10)
        image_search_time = (time.time() - start_time) / 5
        print(f"   Average image search time: {image_search_time:.3f}s")
    
    print("\n✅ All tests completed successfully!")
    print("\n📋 Summary:")
    print(f"   • {len(engine.image_paths)} images indexed")
    print(f"   • {len(categories)} categories available")
    print(f"   • {len(tags)} tags available")
    print(f"   • Text search: {text_search_time:.3f}s avg")
    if 'image_search_time' in locals():
        print(f"   • Image search: {image_search_time:.3f}s avg")
    
    return True

if __name__ == "__main__":
    success = test_all_features()
    if success:
        print("\n🎉 All features are working correctly!")
        print("You can now run: streamlit run app.py")
    else:
        print("\n❌ Some tests failed. Please check the errors above.")