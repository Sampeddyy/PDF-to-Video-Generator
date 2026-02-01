# app.py - UPDATED with "PDF to Video Generator" name and fixed error handling
import streamlit as st
import os
import tempfile
from datetime import datetime
import sys
import traceback

# Add project root to path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

st.set_page_config(
    page_title="PDF to Video Generator",
    page_icon="🎬",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        font-size: 2.8rem;
        color: #FF6B6B;
        text-align: center;
        margin-bottom: 1rem;
        font-weight: bold;
        background: linear-gradient(90deg, #FF6B6B, #4ECDC4);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .sub-header {
        font-size: 1.8rem;
        color: #4ECDC4;
        margin-bottom: 1rem;
        font-weight: bold;
    }
    .stButton > button {
        background: linear-gradient(90deg, #FF6B6B, #4ECDC4);
        color: white;
        font-weight: bold;
        border: none;
        padding: 0.8rem 2.5rem;
        border-radius: 10px;
        font-size: 1.1rem;
        transition: all 0.3s ease;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(0,0,0,0.2);
    }
    .success-box {
        background-color: #d4edda;
        border: 2px solid #c3e6cb;
        border-radius: 10px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    .info-box {
        background-color: #d1ecf1;
        border: 2px solid #bee5eb;
        border-radius: 10px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    .warning-box {
        background-color: #fff3cd;
        border: 2px solid #ffeaa7;
        border-radius: 10px;
        padding: 1.5rem;
        margin: 1rem 0;
    }
    .upload-box {
        border: 3px dashed #4ECDC4;
        border-radius: 15px;
        padding: 2rem;
        text-align: center;
        background-color: #f8f9fa;
        margin: 1rem 0;
    }
    .video-preview {
        border-radius: 15px;
        overflow: hidden;
        box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        margin: 2rem 0;
    }
</style>
""", unsafe_allow_html=True)

# Header
st.markdown('<h1 class="main-header">🎬 PDF to Video Generator</h1>', unsafe_allow_html=True)
st.markdown('<div class="info-box">Transform your PDF documents into engaging videos with AI voiceovers and stock footage in minutes!</div>', unsafe_allow_html=True)

# Initialize session state
if 'pdf_text' not in st.session_state:
    st.session_state.pdf_text = ""
if 'pdf_path' not in st.session_state:
    st.session_state.pdf_path = ""
if 'video_generated' not in st.session_state:
    st.session_state.video_generated = False
if 'video_path' not in st.session_state:
    st.session_state.video_path = ""

# Sidebar
with st.sidebar:
    st.markdown('<h2 class="sub-header">⚙️ Settings</h2>', unsafe_allow_html=True)
    
    # API Keys
    with st.expander("🔑 API Configuration", expanded=True):
        pixabay_key = st.text_input("Pixabay API Key", type="password", 
                                   help="Get free API key from https://pixabay.com/api/docs/")
        freesound_key = st.text_input("Freesound API Key", type="password",
                                     help="Get free API key from https://freesound.org/apiv2/apply/")
    
    # Video Settings
    with st.expander("🎬 Video Settings"):
        video_query = st.text_input("Video Theme", value="nature", 
                                   help="Keywords for stock footage (e.g., nature, city, people, business)")
        min_video_duration = st.slider("Min Video Duration (seconds)", 10, 60, 20)
        target_resolution = st.selectbox("Video Resolution", 
                                        ["1080x1920 (Shorts/Reels)", "1920x1080 (Landscape)", "1080x1080 (Square)"])
    
    # Audio Settings
    with st.expander("🎵 Audio Settings"):
        music_mood = st.selectbox("Background Music Mood", 
                                 ["uplifting", "calm", "epic", "energetic", "emotional", "happy"],
                                 help="Mood of background music")
        bgm_volume = st.slider("Music Volume", 0.0, 1.0, 0.3, 0.1,
                              help="Volume of background music relative to voiceover")
    
    # Voice Settings
    with st.expander("🗣️ Voice Settings"):
        tts_provider = st.selectbox("Voice Provider", ["gtts", "pyttsx3"],
                                   help="Google TTS (online) or pyttsx3 (offline)")
        voice_gender = st.selectbox("Voice Gender", ["female", "male"])
        speaking_rate = st.slider("Speaking Rate", 100, 300, 150, 10,
                                 help="Speed of speech (words per minute)")
    
    # Process button
    st.markdown("---")
    process_btn = st.button("🚀 Generate Video Now", use_container_width=True, type="primary")

# Main tabs
tab1, tab2, tab3, tab4 = st.tabs(["📤 Upload PDF", "✏️ Edit Text", "🎥 Generate Video", "📚 Tutorial"])

with tab1:
    st.markdown('<h2 class="sub-header">Upload Your PDF Document</h2>', unsafe_allow_html=True)
    
    st.markdown('<div class="upload-box">', unsafe_allow_html=True)
    uploaded_file = st.file_uploader("Drag and drop your PDF here", type="pdf", 
                                     key="pdf_uploader", label_visibility="collapsed")
    st.markdown('</div>', unsafe_allow_html=True)
    
    if uploaded_file is not None:
        try:
            # Save uploaded file
            with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
                tmp_file.write(uploaded_file.getvalue())
                pdf_path = tmp_file.name
            
            st.session_state.pdf_path = pdf_path
            
            # Extract text
            try:
                from audio_bot.pdf_processor import PDFProcessor
                
                with st.spinner("📖 Reading PDF document..."):
                    text = PDFProcessor.extract_text(pdf_path)
                    st.session_state.pdf_text = text
                
                st.success(f"✅ PDF uploaded successfully!")
                
                # File info
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("File Name", uploaded_file.name)
                with col2:
                    st.metric("File Size", f"{uploaded_file.size / 1024:.1f} KB")
                with col3:
                    pages = PDFProcessor.count_pages(pdf_path) if hasattr(PDFProcessor, 'count_pages') else "N/A"
                    st.metric("Pages", pages)
                
                # Text preview
                with st.expander("📄 Preview Extracted Text", expanded=True):
                    preview_text = text[:1000] + "..." if len(text) > 1000 else text
                    st.text_area("Text Preview", preview_text, height=200, disabled=True)
                    
                # Text statistics
                st.subheader("📊 Text Analysis")
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Characters", len(text))
                with col2:
                    words = len(text.split())
                    st.metric("Words", words)
                with col3:
                    est_min = words / 150  # Approx 150 words per minute
                    st.metric("Est. Duration", f"{est_min:.1f} min")
                with col4:
                    st.metric("Sentences", text.count('.') + text.count('!') + text.count('?'))
                    
            except ImportError as e:
                st.error(f"❌ Could not process PDF: {str(e)}")
                st.markdown('<div class="warning-box">Please ensure all modules are installed correctly</div>', unsafe_allow_html=True)
                
        except Exception as e:
            st.error(f"❌ Error processing PDF: {str(e)}")

with tab2:
    st.markdown('<h2 class="sub-header">Edit Your Script</h2>', unsafe_allow_html=True)
    
    if st.session_state.pdf_text:
        edited_text = st.text_area("Edit your text below", 
                                  st.session_state.pdf_text, 
                                  height=400,
                                  key="text_editor")
        
        col1, col2, col3 = st.columns([1, 1, 2])
        with col1:
            if st.button("💾 Save Changes", use_container_width=True):
                st.session_state.pdf_text = edited_text
                st.success("✅ Text updated!")
                st.rerun()
                
        with col2:
            if st.button("🔄 Reset to Original", use_container_width=True):
                try:
                    from audio_bot.pdf_processor import PDFProcessor
                    if st.session_state.pdf_path:
                        original_text = PDFProcessor.extract_text(st.session_state.pdf_path)
                        st.session_state.pdf_text = original_text
                        st.success("✅ Text reset to original!")
                        st.rerun()
                except:
                    st.warning("Could not reset text")
        
        # Show current stats
        st.markdown("---")
        st.subheader("📈 Current Statistics")
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Characters", len(edited_text))
        with col2:
            st.metric("Words", len(edited_text.split()))
        with col3:
            est_min = len(edited_text.split()) / 150
            st.metric("Video Length", f"{est_min:.1f} minutes")
        
    else:
        st.info("📄 Please upload a PDF first in the 'Upload PDF' tab to edit the text.")

with tab3:
    st.markdown('<h2 class="sub-header">Generate Your Video</h2>', unsafe_allow_html=True)
    
    if not st.session_state.pdf_text:
        st.warning("📭 Please upload a PDF file first in the 'Upload PDF' tab.")
        st.stop()
    
    if not pixabay_key or not freesound_key:
        st.error("🔑 Please provide both Pixabay and Freesound API keys in the sidebar.")
        st.stop()
    
    # Show current configuration
    st.markdown("### 🎯 Configuration Summary")
    col1, col2 = st.columns(2)
    with col1:
        st.info(f"**PDF Document:** {os.path.basename(st.session_state.pdf_path) if st.session_state.pdf_path else 'Not set'}")
        st.info(f"**Text Length:** {len(st.session_state.pdf_text.split())} words")
        st.info(f"**Video Theme:** {video_query}")
    with col2:
        st.info(f"**Music Mood:** {music_mood}")
        st.info(f"**Resolution:** {target_resolution}")
        st.info(f"**Voice:** {voice_gender.capitalize()} ({tts_provider})")
    
    # Generate button
    if process_btn:
        with st.spinner("🎬 Generating video... This may take 2-5 minutes."):
            try:
                # Set environment variables
                os.environ["PIXABAY_API_KEY"] = pixabay_key
                os.environ["FREESOUND_API_KEY"] = freesound_key
                
                # Generate timestamp
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                
                # Create output directories
                os.makedirs("audio_output", exist_ok=True)
                os.makedirs("video_output", exist_ok=True)
                
                # Step 1: Generate audio
                st.info("🔊 Step 1/4: Generating speech audio...")
                try:
                    from audio_bot.text_to_speech import generate_speech
                    audio_filename = f"audio_{timestamp}.mp3"
                    audio_path = os.path.join("audio_output", audio_filename)
                    
                    generate_speech(
                        st.session_state.pdf_text, 
                        audio_path, 
                        provider=tts_provider, 
                        gender=voice_gender
                    )
                    st.success("✅ Audio generated successfully!")
                except Exception as e:
                    st.error(f"❌ Audio generation failed: {str(e)}")
                    st.stop()
                
                # Step 2: Generate video
                st.info("🎬 Step 2/4: Creating video with captions...")
                try:
                    from video_bot.video_maker import make_video
                    
                    # Map resolution
                    if "1080x1920" in target_resolution:
                        target_width, target_height = 1080, 1920
                    elif "1920x1080" in target_resolution:
                        target_width, target_height = 1920, 1080
                    else:
                        target_width, target_height = 1080, 1080
                    
                    final_video_path = make_video(
                        pdf_path=st.session_state.pdf_path,
                        audio_path=audio_path,
                        video_query=video_query,
                        min_video_duration=min_video_duration,
                        music_mood=music_mood,
                        bgm_volume=bgm_volume
                    )
                    
                    # Check if video was created
                    if final_video_path and os.path.exists(final_video_path):
                        st.session_state.video_generated = True
                        st.session_state.video_path = final_video_path
                        
                        st.success("✅ Video generated successfully!")
                        st.balloons()
                        
                        # Display video
                        st.markdown("### 🎥 Video Preview")
                        st.markdown('<div class="video-preview">', unsafe_allow_html=True)
                        st.video(final_video_path)
                        st.markdown('</div>', unsafe_allow_html=True)
                        
                        # Video info
                        st.subheader("📊 Video Information")
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("File Size", f"{os.path.getsize(final_video_path) / (1024*1024):.1f} MB")
                        with col2:
                            import cv2
                            cap = cv2.VideoCapture(final_video_path)
                            fps = cap.get(cv2.CAP_PROP_FPS)
                            frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                            duration = frame_count / fps if fps > 0 else 0
                            cap.release()
                            st.metric("Duration", f"{duration:.1f}s")
                        with col3:
                            st.metric("Resolution", f"{target_width}x{target_height}")
                        
                        # Download button
                        st.markdown("### 📥 Download Your Video")
                        with open(final_video_path, "rb") as f:
                            video_bytes = f.read()
                        
                        col1, col2, col3 = st.columns([1, 2, 1])
                        with col2:
                            st.download_button(
                                label="💾 Download Video File",
                                data=video_bytes,
                                file_name=f"pdf_video_{timestamp}.mp4",
                                mime="video/mp4",
                                use_container_width=True
                            )
                    else:
                        # Try to find the latest video in output folder
                        video_output_dir = "video_output"
                        if os.path.exists(video_output_dir):
                            video_files = [f for f in os.listdir(video_output_dir) if f.endswith('.mp4')]
                            if video_files:
                                # Get the latest file
                                latest_video = max(video_files, key=lambda x: os.path.getctime(os.path.join(video_output_dir, x)))
                                final_video_path = os.path.join(video_output_dir, latest_video)
                                
                                if os.path.exists(final_video_path):
                                    st.success("✅ Video found! (Using latest generated video)")
                                    st.video(final_video_path)
                                    
                                    with open(final_video_path, "rb") as f:
                                        video_bytes = f.read()
                                    
                                    st.download_button(
                                        label="📥 Download Video",
                                        data=video_bytes,
                                        file_name=latest_video,
                                        mime="video/mp4"
                                    )
                                else:
                                    st.error("❌ Video file not found in output directory")
                            else:
                                st.error("❌ No video files found in output directory")
                        else:
                            st.error("❌ Video output directory not found")
                            
                except ImportError as e:
                    st.error(f"❌ Could not import video_maker: {str(e)}")
                    st.code(traceback.format_exc())
                except Exception as e:
                    st.error(f"❌ Video generation failed: {str(e)}")
                    # Show logs if available
                    st.code(traceback.format_exc())
                    
            except Exception as e:
                st.error(f"❌ Unexpected error: {str(e)}")
                st.code(traceback.format_exc())
    
    elif st.session_state.video_generated and st.session_state.video_path:
        # Show previously generated video
        st.success("🎉 Video already generated!")
        st.video(st.session_state.video_path)
        
        with open(st.session_state.video_path, "rb") as f:
            video_bytes = f.read()
        
        st.download_button(
            label="📥 Download Previous Video",
            data=video_bytes,
            file_name=os.path.basename(st.session_state.video_path),
            mime="video/mp4"
        )
        
        if st.button("🔄 Generate New Video"):
            st.session_state.video_generated = False
            st.session_state.video_path = ""
            st.rerun()

with tab4:
    st.markdown('<h2 class="sub-header">📚 How to Use PDF to Video Generator</h2>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        ### 🚀 Quick Start Guide
        
        1. **Upload PDF** - Go to Upload PDF tab and select your document
        2. **Edit Text** - Review and edit the extracted text if needed
        3. **Configure** - Set API keys and preferences in sidebar
        4. **Generate** - Click "Generate Video Now" button
        5. **Download** - Preview and download your video
        
        ### 🔑 Get API Keys
        
        **Pixabay** (Free):
        - Visit: https://pixabay.com/api/docs/
        - Sign up and get API key
        - Used for stock videos
        
        **Freesound** (Free):
        - Visit: https://freesound.org/apiv2/apply/
        - Create account and apply
        - Used for background music
        """)
    
    with col2:
        st.markdown("""
        ### ⚙️ Recommended Settings
        
        **For Best Results:**
        - **Video Theme**: Use specific keywords (nature, business, technology)
        - **Music Mood**: Match to content tone
        - **Resolution**: 1080x1920 for social media
        - **Voice**: Female voice for clarity
        
        ### 🎯 Tips & Tricks
        
        1. **PDF Quality**: Use clean, text-based PDFs for best extraction
        2. **Text Length**: 500-2000 words works best
        3. **Video Duration**: Aim for 1-3 minute videos
        4. **Background Music**: Keep volume at 0.3 for balance
        
        ### 🆘 Troubleshooting
        
        - **API Errors**: Check keys are correctly entered
        - **Video Not Playing**: Check file path and permissions
        - **Audio Issues**: Ensure text is not too long
        - **Slow Generation**: Video creation takes 2-5 minutes
        """)
    
    st.markdown("---")
    st.markdown("""
    ### 📞 Support
    
    **Common Issues:**
    - Ensure all dependencies are installed
    - Check internet connection for API calls
    - Verify PDF is not password protected
    - Make sure output folders exist
    
    **Need Help?**
    - Check the console for detailed error messages
    - Verify API keys are working
    - Try with a simple PDF first
    """)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; padding: 2rem;">
    <p style="font-size: 1.2rem; font-weight: bold; margin-bottom: 0.5rem;">
        🎬 PDF to Video Generator v2.0
    </p>
    <p style="margin-bottom: 0.5rem;">
        Transform documents into engaging videos with AI
    </p>
    <p style="font-size: 0.9rem;">
        Built with Streamlit • Python • MoviePy • OpenCV
    </p>
</div>
""", unsafe_allow_html=True)