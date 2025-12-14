#!/usr/bin/env python3
"""
Demo script to showcase the enhanced image search engine features
"""

from search_engine import ImageSearchEngine
import os

def main():
    print("🔍 Advanced Image Search Engine Demo")
    print("=" * 50)
    
    # Initialize search engine
    engine = ImageSearchEngine()
    
    if engine.index is None:
        print("❌ Search index not found. Please run 'python index_builder.py' first.")
        return
    
    print(f"✅ Loaded search engine with {len(engine.image_paths)} images")
    
    # Show available categories and tags
    categories = engine.get_available_categories()
    tags = engine.get_available_tags()
    
    print(f"\n📊 Dataset Statistics:")
    print(f"   Categories: {categories}")
    print(f"   Tags: {tags}")
    
    # Demo text search
    print(f"\n🔍 Text Search Demo:")
    queries = ["landscape", "colorful", "outdoor scene"]
    
    for query in queries:
        print(f"\n   Query: '{query}'")
        results = engine.search_by_text(query, top_k=3)
        
        if results:
            for i, result in enumerate(results[:3]):
                path = result['path']
                score = result['score']
                metadata = result['metadata']
                
                print(f"   {i+1}. {os.path.basename(path)} (score: {score:.3f})")
                print(f"      Category: {metadata.get('category', 'N/A')}")
                print(f"      Tags: {', '.join(metadata.get('tags', []))}")
                print(f"      Caption: {metadata.get('caption', 'N/A')[:50]}...")
        else:
            print("   No results found")
    
    # Demo filtering
    print(f"\n🔍 Filtered Search Demo:")
    if categories:
        category = categories[0]
        print(f"   Searching for 'nature' in category '{category}':")
        results = engine.search_by_text("nature", top_k=5, category_filter=category)
        print(f"   Found {len(results)} results with category filter")
    
    if tags:
        tag = tags[0]
        print(f"   Searching for 'landscape' with tag '{tag}':")
        results = engine.search_by_text("landscape", top_k=5, tag_filter=tag)
        print(f"   Found {len(results)} results with tag filter")
    
    # Demo image captioning
    print(f"\n🏷️ Image Captioning Demo:")
    sample_image = engine.image_paths[0]
    print(f"   Generating caption for: {os.path.basename(sample_image)}")
    
    try:
        caption = engine.model.generate_caption(sample_image)
        print(f"   Generated caption: '{caption}'")
        
        # Search using the generated caption
        print(f"   Searching using generated caption...")
        results = engine.search_by_text(caption, top_k=3)
        print(f"   Found {len(results)} similar images using the caption")
        
    except Exception as e:
        print(f"   Caption generation failed: {e}")
    
    print(f"\n🎉 Demo complete! To explore more features:")
    print(f"   • Run 'streamlit run app.py' for the full web interface")
    print(f"   • Run 'streamlit run metadata_manager.py' for metadata editing")
    print(f"   • Upload your own images through the web interface")

if __name__ == "__main__":
    main()