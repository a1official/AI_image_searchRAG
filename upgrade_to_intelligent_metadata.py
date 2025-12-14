#!/usr/bin/env python3
"""
Upgrade existing dataset to use intelligent metadata generation
"""

from search_engine import ImageSearchEngine
from metadata_generator import IntelligentMetadataGenerator
import os

def upgrade_existing_dataset():
    print("🚀 Upgrading Dataset to Intelligent Metadata System")
    print("=" * 60)
    
    # Initialize components
    search_engine = ImageSearchEngine()
    generator = IntelligentMetadataGenerator()
    
    if search_engine.index is None:
        print("❌ No existing search index found")
        return False
    
    print(f"✅ Found existing index with {len(search_engine.image_paths)} images")
    
    # Upgrade metadata for all existing images
    upgraded_count = 0
    
    for i, image_path in enumerate(search_engine.image_paths):
        if not os.path.exists(image_path):
            print(f"⚠️ Skipping missing file: {image_path}")
            continue
        
        print(f"\n{i+1}/{len(search_engine.image_paths)} Upgrading: {os.path.basename(image_path)}")
        
        try:
            # Get existing metadata
            existing_metadata = search_engine.get_image_metadata(image_path)
            original_name = existing_metadata.get('original_name', os.path.basename(image_path))
            
            # Generate new intelligent metadata
            new_metadata = generator.generate_comprehensive_metadata(image_path, original_name)
            
            # Preserve some existing metadata if it exists
            if existing_metadata:
                # Keep original upload source info
                if 'upload_source' in existing_metadata:
                    new_metadata['upload_source'] = existing_metadata['upload_source']
                
                # Keep any custom user-added metadata
                for key in ['custom_tags', 'user_notes', 'rating']:
                    if key in existing_metadata:
                        new_metadata[key] = existing_metadata[key]
            
            # Update metadata in search engine
            search_engine.metadata[image_path] = new_metadata
            upgraded_count += 1
            
            print(f"   ✅ Generated: {len(new_metadata.get('tags', []))} tags, {len(new_metadata.get('keywords', []))} keywords")
            
        except Exception as e:
            print(f"   ❌ Failed to upgrade {os.path.basename(image_path)}: {e}")
    
    # Save updated metadata
    if upgraded_count > 0:
        try:
            search_engine._save_metadata()
            print(f"\n🎉 Successfully upgraded {upgraded_count} images!")
            
            # Show improvement statistics
            print(f"\n📊 Upgrade Statistics:")
            
            total_tags = sum(len(meta.get('tags', [])) for meta in search_engine.metadata.values())
            total_keywords = sum(len(meta.get('keywords', [])) for meta in search_engine.metadata.values())
            
            print(f"   • Total tags generated: {total_tags}")
            print(f"   • Total keywords generated: {total_keywords}")
            print(f"   • Average tags per image: {total_tags/len(search_engine.metadata):.1f}")
            print(f"   • Average keywords per image: {total_keywords/len(search_engine.metadata):.1f}")
            
            # Show category distribution
            categories = {}
            for meta in search_engine.metadata.values():
                cat = meta.get('category', 'unknown')
                categories[cat] = categories.get(cat, 0) + 1
            
            print(f"   • Category distribution: {categories}")
            
            return True
            
        except Exception as e:
            print(f"❌ Failed to save upgraded metadata: {e}")
            return False
    
    else:
        print("❌ No images were upgraded")
        return False

def test_upgraded_search():
    """Test search performance with upgraded metadata"""
    print(f"\n🔍 Testing Search Performance with Upgraded Metadata")
    print("-" * 50)
    
    search_engine = ImageSearchEngine()
    
    # Test queries that should benefit from intelligent metadata
    test_queries = [
        "bright colorful sunset",
        "outdoor nature landscape", 
        "urban city architecture",
        "person portrait people",
        "dark moody night",
        "water ocean waves"
    ]
    
    for query in test_queries:
        try:
            results = search_engine.search_by_text(query, top_k=3)
            print(f"\n   Query: '{query}'")
            print(f"   Results: {len(results)} found")
            
            if results:
                for i, result in enumerate(results[:2]):
                    score = result['score']
                    metadata = result.get('metadata', {})
                    
                    # Show why this result matched
                    matches = []
                    if 'keywords' in metadata:
                        keyword_matches = [kw for kw in metadata['keywords'] if any(word in kw for word in query.lower().split())]
                        if keyword_matches:
                            matches.append(f"keywords: {', '.join(keyword_matches[:3])}")
                    
                    if 'tags' in metadata:
                        tag_matches = [tag for tag in metadata['tags'] if any(word in tag for word in query.lower().split())]
                        if tag_matches:
                            matches.append(f"tags: {', '.join(tag_matches[:3])}")
                    
                    print(f"     {i+1}. Score: {score:.1f} - Matches: {'; '.join(matches) if matches else 'semantic similarity'}")
            
        except Exception as e:
            print(f"   ❌ Search failed: {e}")

if __name__ == "__main__":
    success = upgrade_existing_dataset()
    
    if success:
        test_upgraded_search()
        
        print(f"\n🎯 Next Steps:")
        print(f"   1. Run 'streamlit run app.py' to test the enhanced search")
        print(f"   2. Upload new images to see intelligent metadata in action")
        print(f"   3. Try complex searches like 'bright outdoor sunset nature'")
        print(f"   4. Use the metadata manager to view detailed metadata")
    else:
        print(f"\n❌ Upgrade failed. Please check the errors above.")