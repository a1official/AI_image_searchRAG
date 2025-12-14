import streamlit as st
from PIL import Image
from search_engine import ImageSearchEngine
import os
import uuid
import io

st.set_page_config(page_title="AI Image Search", layout="wide")
st.title("Advanced Image Search Engine")
st.markdown("*Powered by FAISS, CLIP, and BLIP*")

@st.cache_resource
def load_search_engine():
    return ImageSearchEngine()

search_engine = load_search_engine()

if search_engine.index is None:
    st.error("Search index not found! Please run: python index_builder.py")
    st.stop()

with st.sidebar:
    st.header("Advanced Features")

    st.subheader("Upload New Images")
    uploaded_files = st.file_uploader(
        "Add images to dataset",
        type=["jpg", "jpeg", "png"],
        accept_multiple_files=True
    )

    if uploaded_files and st.button("Add to Dataset"):
        success_count = 0
        progress_bar = st.progress(0)
        status_text = st.empty()
        
        for i, uploaded_file in enumerate(uploaded_files):
            try:
                status_text.text(f"Processing {uploaded_file.name}...")
                
                # Save file
                file_extension = uploaded_file.name.split('.')[-1]
                unique_filename = f"uploaded_{uuid.uuid4().hex[:8]}.{file_extension}"
                file_path = os.path.join("dataset", unique_filename)

                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())

                # Basic metadata (will be enhanced by intelligent generator)
                basic_metadata = {
                    "original_name": uploaded_file.name,
                    "upload_source": "user_interface"
                }

                # Add to index with intelligent metadata generation
                if search_engine.add_image_to_index(file_path, basic_metadata, generate_intelligent_metadata=True):
                    success_count += 1
                    st.success(f"✅ Added {uploaded_file.name} with intelligent metadata")
                else:
                    st.error(f"❌ Failed to process {uploaded_file.name}")
                    
            except Exception as e:
                st.error(f"❌ Failed to upload {uploaded_file.name}: {e}")
            
            # Update progress
            progress_bar.progress((i + 1) / len(uploaded_files))
        
        status_text.text(f"Completed! Added {success_count}/{len(uploaded_files)} images")
        
        if success_count > 0:
            st.balloons()
            st.info(f"🧠 Generated intelligent metadata for {success_count} images including:")
            st.markdown("""
            - **Automatic captions** using BLIP AI
            - **Smart categorization** based on image content
            - **Comprehensive tags** for better searchability
            - **Color analysis** and visual properties
            - **Scene understanding** (indoor/outdoor, time of day, mood)
            - **Object detection** and activity recognition
            - **Search keywords** for enhanced text search
            """)
            
            # Show sample metadata for the first uploaded image
            if success_count > 0:
                with st.expander("🔍 View Sample Generated Metadata"):
                    # Find the last uploaded image
                    latest_images = [path for path in search_engine.image_paths if 'uploaded_' in path]
                    if latest_images:
                        sample_path = latest_images[-1]
                        sample_metadata = search_engine.get_image_metadata(sample_path)
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            if os.path.exists(sample_path):
                                st.image(sample_path, caption="Sample Image", width=200)
                        
                        with col2:
                            st.json(sample_metadata)

    st.subheader("Filters")
    categories = search_engine.get_available_categories()
    category_filter = st.selectbox("Category", ["All"] + categories)
    category_filter = None if category_filter == "All" else category_filter

    tags = search_engine.get_available_tags()
    tag_filter = st.selectbox("Tag", ["All"] + tags)
    tag_filter = None if tag_filter == "All" else tag_filter

    results_per_page = st.slider("Results per page", 5, 20, 10)

tab1, tab2, tab3 = st.tabs(["Image Search", "Text Search", "Image Captioning"])

if 'current_page' not in st.session_state:
    st.session_state.current_page = 0

def display_results(results, results_per_page):
    if not results:
        st.warning("No results found.")
        return

    total_results = len(results)
    total_pages = (total_results - 1) // results_per_page + 1

    col1, col2, col3 = st.columns([1, 2, 1])
    with col1:
        if st.button("Previous", disabled=st.session_state.current_page == 0):
            st.session_state.current_page -= 1
            st.rerun()
    with col2:
        st.write(f"Page {st.session_state.current_page + 1} of {total_pages}")
    with col3:
        if st.button("Next", disabled=st.session_state.current_page >= total_pages - 1):
            st.session_state.current_page += 1
            st.rerun()

    start_idx = st.session_state.current_page * results_per_page
    end_idx = min(start_idx + results_per_page, total_results)
    page_results = results[start_idx:end_idx]

    cols = st.columns(5)
    for i, result in enumerate(page_results):
        with cols[i % 5]:
            if os.path.exists(result['path']):
                st.image(result['path'], width=150)
                st.caption(f"Score: {result['score']:.2f}")

                metadata = result.get('metadata', {})
                if metadata:
                    with st.expander("Details"):
                        if 'category' in metadata:
                            st.write(f"Category: {metadata['category']}")
                        if 'tags' in metadata:
                            st.write(f"Tags: {', '.join(metadata['tags'])}")

with tab1:
    st.header("Image-to-Image Search")

    uploaded = st.file_uploader("Upload an image", type=["jpg", "jpeg", "png"], key="img_search")
    if uploaded:
        try:
            # Debug info
            st.info(f"File type: {type(uploaded)}")
            st.info(f"Has getvalue: {hasattr(uploaded, 'getvalue')}")
            
            # Use getvalue() for Streamlit UploadedFile
            if hasattr(uploaded, 'getvalue'):
                image_bytes = uploaded.getvalue()
                st.info(f"Got {len(image_bytes)} bytes")
                
                # Validate that we got bytes
                if not isinstance(image_bytes, bytes):
                    st.error(f"Expected bytes, got {type(image_bytes)}")
                    st.stop()
                
                # Create BytesIO object and open with PIL
                bytes_io = io.BytesIO(image_bytes)
                img = Image.open(bytes_io).convert("RGB")
                st.success(f"Successfully loaded image: {img.size}")
            else:
                # Fallback for other file objects
                st.info("Using fallback method")
                uploaded.seek(0)
                img = Image.open(uploaded).convert("RGB")
        except Exception as e:
            st.error(f"Error loading image: {str(e)}")
            st.error(f"File type: {type(uploaded)}")
            st.error(f"File name: {uploaded.name if hasattr(uploaded, 'name') else 'Unknown'}")
            st.error("Please try uploading a different image file.")
            st.stop()
        st.image(img, caption="Query Image", width=300)

        if st.button("Search Similar Images"):
            with st.spinner("Searching..."):
                try:
                    # Search using the uploaded file
                    results = search_engine.search_by_image(
                        uploaded,
                        top_k=50,
                        category_filter=category_filter,
                        tag_filter=tag_filter
                    )
                    st.session_state.image_results = results
                    st.session_state.current_page = 0
                    
                    if results:
                        st.success(f"Found {len(results)} similar images!")
                    else:
                        st.warning("No similar images found.")
                        
                except Exception as e:
                    st.error(f"Search failed: {str(e)}")
                    # Show more details for debugging
                    with st.expander("Error Details"):
                        import traceback
                        st.code(traceback.format_exc())

    if 'image_results' in st.session_state:
        st.subheader(f"Found {len(st.session_state.image_results)} similar images")
        display_results(st.session_state.image_results, results_per_page)

with tab2:
    st.header("Text-to-Image Search")
    st.write("Enter a description to find matching images using natural language.")

    # Text input
    query = st.text_input(
        "Search query:", 
        placeholder="e.g., 'sunset over mountains', 'red car in city', 'person walking dog'",
        help="Describe what you're looking for in natural language"
    )
    
    # Search button and options
    col1, col2 = st.columns([3, 1])
    with col1:
        search_button = st.button("🔍 Search Images", type="primary", disabled=not query)
    with col2:
        if query:
            auto_search = st.checkbox("Auto-search", value=False, help="Search as you type")
    
    # Perform search
    should_search = False
    if query and len(query.strip()) > 0:
        if search_button:
            should_search = True
        elif 'auto_search' in locals() and auto_search and len(query.strip()) > 2:
            should_search = True
    
    if should_search:
        query = query.strip()
        
        # Reset pagination when new search
        if st.session_state.get('last_text_query') != query:
            st.session_state.current_page = 0
        
        st.session_state.last_text_query = query
        
        with st.spinner("🔍 Searching for matching images..."):
            try:
                results = search_engine.search_by_text(
                    query,
                    top_k=50,
                    category_filter=category_filter,
                    tag_filter=tag_filter
                )
                
                st.session_state.text_results = results
                
                # Show search info
                if results:
                    st.success(f"✅ Found {len(results)} matching images for '{query}'")
                else:
                    st.warning(f"🔍 No images found for '{query}'. Try different keywords or remove filters.")
                    
                    # Suggest alternative searches
                    suggestions = []
                    if category_filter:
                        suggestions.append("Try removing the category filter")
                    if tag_filter:
                        suggestions.append("Try removing the tag filter")
                    if len(query.split()) > 1:
                        suggestions.append(f"Try searching for individual words: {', '.join(query.split())}")
                    
                    if suggestions:
                        st.info("💡 Suggestions: " + " • ".join(suggestions))
                    
            except Exception as e:
                st.error(f"❌ Search failed: {str(e)}")
                with st.expander("Error Details"):
                    import traceback
                    st.code(traceback.format_exc())
                st.session_state.text_results = []

    # Display results if available
    if hasattr(st.session_state, 'text_results') and st.session_state.text_results:
        if hasattr(st.session_state, 'last_text_query'):
            st.subheader(f"📋 Results for: '{st.session_state.last_text_query}'")
            
            # Show search statistics
            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric("Total Results", len(st.session_state.text_results))
            with col2:
                if st.session_state.text_results:
                    avg_score = sum(r['score'] for r in st.session_state.text_results) / len(st.session_state.text_results)
                    st.metric("Avg. Score", f"{avg_score:.1f}")
            with col3:
                best_score = min(r['score'] for r in st.session_state.text_results) if st.session_state.text_results else 0
                st.metric("Best Match", f"{best_score:.1f}")
            with col4:
                # Add a "Clear Results" button
                if st.button("🗑️ Clear Results", help="Clear search results"):
                    if 'text_results' in st.session_state:
                        del st.session_state.text_results
                    if 'last_text_query' in st.session_state:
                        del st.session_state.last_text_query
                    st.session_state.current_page = 0
                    st.rerun()
            
            display_results(st.session_state.text_results, results_per_page)

    # Search suggestions when no query
    if not query:
        st.info("💡 **Search Tips:**")
        st.markdown("""
        - Use descriptive terms: *"golden retriever playing in park"*
        - Include colors: *"blue ocean waves"*
        - Describe scenes: *"city street at night"*
        - Mention objects: *"red sports car"*
        - Add emotions: *"happy children laughing"*
        """)
        
        st.subheader("⚡ Quick Searches:")
        quick_searches = [
            ("🌅 Sunset", "sunset"),
            ("🌊 Ocean", "ocean"), 
            ("🏔️ Mountain", "mountain"),
            ("🌳 Nature", "nature"),
            ("🏙️ City", "city"),
            ("🌈 Colorful", "colorful"),
            ("🌞 Outdoor", "outdoor"),
            ("🏠 Building", "building")
        ]
        
        cols = st.columns(4)
        for i, (label, search_term) in enumerate(quick_searches):
            with cols[i % 4]:
                if st.button(label, key=f"quick_{search_term}", help=f"Search for '{search_term}'"):
                    # Trigger search with the quick term
                    try:
                        results = search_engine.search_by_text(
                            search_term, 
                            top_k=50,
                            category_filter=category_filter,
                            tag_filter=tag_filter
                        )
                        st.session_state.text_results = results
                        st.session_state.last_text_query = search_term
                        st.session_state.current_page = 0
                        st.rerun()
                    except Exception as e:
                        st.error(f"Quick search failed: {e}")

with tab3:
    st.header("Automatic Image Captioning")

    caption_upload = st.file_uploader("Upload image for captioning", type=["jpg", "png"], key="caption")
    if caption_upload:
        try:
            # Use getvalue() for Streamlit UploadedFile
            if hasattr(caption_upload, 'getvalue'):
                image_bytes = caption_upload.getvalue()
                # Validate that we got bytes
                if not isinstance(image_bytes, bytes):
                    st.error(f"Expected bytes, got {type(image_bytes)}")
                    st.stop()
                
                # Create BytesIO object and open with PIL
                bytes_io = io.BytesIO(image_bytes)
                img = Image.open(bytes_io).convert("RGB")
            else:
                # Fallback for other file objects
                caption_upload.seek(0)
                img = Image.open(caption_upload).convert("RGB")
        except Exception as e:
            st.error(f"Error loading image: {str(e)}")
            st.error("Please try uploading a different image file.")
            st.stop()
        st.image(img, caption="Image to Caption", width=400)

        if st.button("Generate Caption"):
            with st.spinner("Generating caption..."):
                try:
                    # Generate caption using the uploaded file
                    caption = search_engine.model.generate_caption(caption_upload)
                    st.success(f"Generated Caption: {caption}")

                    if st.button("Search with Caption"):
                        results = search_engine.search_by_text(caption, top_k=50)
                        st.session_state.caption_results = results
                        st.session_state.current_page = 0

                except Exception as e:
                    st.error(f"Caption generation failed: {e}")

    if 'caption_results' in st.session_state:
        st.subheader("Images matching the caption")
        display_results(st.session_state.caption_results, results_per_page)

st.markdown("---")
col1, col2, col3 = st.columns(3)
with col1:
    st.metric("Total Images", len(search_engine.image_paths))
with col2:
    st.metric("Categories", len(search_engine.get_available_categories()))
with col3:
    st.metric("Tags", len(search_engine.get_available_tags()))
