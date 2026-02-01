# video_maker.py - COMPLETE PILLOW 12+ COMPATIBLE VERSION
import os
import sys
import numpy as np
from moviepy.editor import (
    VideoFileClip,
    AudioFileClip,
    CompositeVideoClip,
    CompositeAudioClip,
    TextClip,
    ColorClip
)
from moviepy.video.fx.loop import loop
import textwrap
from datetime import datetime

# Add parent directory to path
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

# Import video_fetcher
try:
    from video_bot.video_fetcher import fetch_random_video, fetch_random_music
    VIDEO_FETCHER_AVAILABLE = True
except ImportError:
    VIDEO_FETCHER_AVAILABLE = False
    print("⚠️ video_fetcher not available")

def create_caption_with_opencv(text, duration, video_size):
    """Create caption using OpenCV instead of Pillow"""
    try:
        import cv2
        import numpy as np
        
        height, width = 200, video_size[0]
        
        # Create black background with transparency
        img = np.zeros((height, width, 4), dtype=np.uint8)
        
        # Add text with OpenCV
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 1.5
        thickness = 3
        color = (255, 255, 255, 255)  # White
        outline_color = (0, 0, 0, 255)  # Black
        
        # Get text size
        text_size = cv2.getTextSize(text, font, font_scale, thickness)[0]
        text_x = (width - text_size[0]) // 2
        text_y = (height + text_size[1]) // 2
        
        # Add outline (draw multiple times with offset)
        for dx, dy in [(-2, -2), (-2, 2), (2, -2), (2, 2), (-2, 0), (2, 0), (0, -2), (0, 2)]:
            cv2.putText(img, text, (text_x + dx, text_y + dy), font, font_scale, outline_color, thickness, cv2.LINE_AA)
        
        # Add main text
        cv2.putText(img, text, (text_x, text_y), font, font_scale, color, thickness, cv2.LINE_AA)
        
        # Convert to MoviePy clip
        from moviepy.editor import ImageClip
        clip = ImageClip(img).set_duration(duration).set_position(('center', 'center'))
        return clip
        
    except ImportError:
        # If OpenCV not available, use MoviePy TextClip
        print("⚠️ OpenCV not available, using MoviePy TextClip")
        return create_caption_moviepy(text, duration, video_size)

def create_caption_moviepy(text, duration, video_size):
    """Create caption using MoviePy's TextClip (no Pillow dependency)"""
    try:
        txt_clip = TextClip(
            text,
            fontsize=60,
            color='white',
            stroke_color='black',
            stroke_width=2,
            font='Arial-Bold',
            size=(video_size[0] - 100, 180),
            method='caption',
            align='center',
            transparent=True
        )
        txt_clip = txt_clip.set_position(('center', 'center')).set_duration(duration)
        return txt_clip
    except Exception as e:
        print(f"⚠️ TextClip failed: {e}")
        # Return empty clip
        return TextClip("", size=(1, 1), duration=0.01)

def make_video(pdf_path, audio_path, video_query="people", min_video_duration=15, 
               music_mood="uplifting", bgm_volume=0.3):
    """
    MAIN FUNCTION - COMPLETELY PILLOW-INDEPENDENT
    """
    print("🚀 Starting video generation (Pillow-free)...")
    
    try:
        # Get base directory
        base = os.path.dirname(parent_dir)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Create output directories
        video_output_dir = os.path.join(base, "video_output")
        audio_output_dir = os.path.join(base, "audio_output")
        os.makedirs(video_output_dir, exist_ok=True)
        os.makedirs(audio_output_dir, exist_ok=True)
        
        # Define paths
        temp_video_path = os.path.join(video_output_dir, f"temp_video_{timestamp}.mp4")
        final_output_path = os.path.join(video_output_dir, f"final_{timestamp}.mp4")
        bgm_path = os.path.join(audio_output_dir, f"bgm_{timestamp}.mp3")
        
        # Step 1: Extract text
        print("📄 Extracting text from PDF...")
        try:
            from audio_bot.pdf_processor import PDFProcessor
            text = PDFProcessor.extract_text(pdf_path)
            if not text or len(text.strip()) < 10:
                text = "Audio to Video Generator - Created with AI"
        except:
            text = "Audio to Video Generator - Created with AI"
        
        # Step 2: Load audio
        print("🎧 Loading audio...")
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Audio file not found: {audio_path}")
        
        narration_audio = AudioFileClip(audio_path)
        narration_duration = narration_audio.duration
        print(f"📏 Audio duration: {narration_duration:.1f}s")
        
        # Step 3: Get background video
        print("📹 Getting background video...")
        if VIDEO_FETCHER_AVAILABLE:
            try:
                fetch_random_video(temp_video_path, query=video_query, min_duration=min_video_duration)
                print("✅ Background video downloaded")
            except Exception as e:
                print(f"⚠️ Video fetch failed: {e}")
                # Create color background
                bg_clip = ColorClip(size=(1080, 1920), color=(30, 40, 60), duration=narration_duration)
                bg_clip.write_videofile(temp_video_path, fps=24, verbose=False)
        else:
            # Create color background
            bg_clip = ColorClip(size=(1080, 1920), color=(30, 40, 60), duration=narration_duration)
            bg_clip.write_videofile(temp_video_path, fps=24, verbose=False)
        
        # Step 4: Get background music
        print("🎶 Getting background music...")
        bgm_available = False
        if VIDEO_FETCHER_AVAILABLE:
            try:
                fetch_random_music(bgm_path, mood=music_mood, min_duration=narration_duration)
                bgm_available = True
                print("✅ Background music downloaded")
            except Exception as e:
                print(f"⚠️ Music fetch failed: {e}")
                bgm_available = False
        
        # Step 5: Process video
        print("🎥 Processing video...")
        video_clip = VideoFileClip(temp_video_path)
        
        # Resize to 1080x1920 (Shorts/Reels format)
        target_width, target_height = 1080, 1920
        video_clip = video_clip.resize(height=target_height)
        
        # Crop or add padding
        if video_clip.w > target_width:
            x_center = video_clip.w // 2
            video_clip = video_clip.crop(
                x1=x_center - target_width // 2,
                x2=x_center + target_width // 2,
                y1=0,
                y2=target_height
            )
        elif video_clip.w < target_width:
            padding = (target_width - video_clip.w) // 2
            video_clip = video_clip.margin(left=padding, right=padding, color=(0, 0, 0))
        
        # Adjust duration
        if video_clip.duration < narration_duration:
            video_clip = loop(video_clip, duration=narration_duration)
        else:
            video_clip = video_clip.subclip(0, narration_duration)
        
        # Step 6: Create captions
        print("💬 Creating captions...")
        # Split text into lines
        lines = textwrap.wrap(text, width=35)
        if not lines:
            lines = [text]
        
        duration_per_line = narration_duration / len(lines)
        caption_clips = []
        
        for i, line in enumerate(lines):
            start_time = i * duration_per_line
            # Try OpenCV first, fallback to MoviePy
            try:
                import cv2
                caption = create_caption_with_opencv(line, duration_per_line, video_clip.size)
            except:
                caption = create_caption_moviepy(line, duration_per_line, video_clip.size)
            
            caption = caption.set_start(start_time)
            caption_clips.append(caption)
        
        # Step 7: Mix audio
        print("🔊 Mixing audio...")
        if bgm_available and os.path.exists(bgm_path):
            try:
                background_audio = AudioFileClip(bgm_path)
                if background_audio.duration > narration_duration:
                    background_audio = background_audio.subclip(0, narration_duration)
                background_audio = background_audio.volumex(bgm_volume)
                final_audio = CompositeAudioClip([narration_audio, background_audio])
            except:
                final_audio = narration_audio
        else:
            final_audio = narration_audio
        
        # Step 8: Compose final video
        print("🎞 Composing final video...")
        if caption_clips:
            final_video = CompositeVideoClip([video_clip] + caption_clips)
        else:
            final_video = video_clip
        
        final_video = final_video.set_audio(final_audio)
        
        # Step 9: Export
        print("💾 Exporting video...")
        final_video.write_videofile(
            final_output_path,
            codec="libx264",
            audio_codec="aac",
            fps=24,
            verbose=False,
            logger=None,
            threads=4
        )
        
        # Step 10: Cleanup
        print("🧹 Cleaning up...")
        for temp_file in [temp_video_path]:
            if os.path.exists(temp_file):
                try:
                    os.remove(temp_file)
                except:
                    pass
        
        if bgm_available and os.path.exists(bgm_path):
            try:
                os.remove(bgm_path)
            except:
                pass
        
        print(f"✅ SUCCESS! Video saved to: {final_output_path}")
        print(f"📏 Duration: {narration_duration:.1f}s")
        print(f"📐 Resolution: 1080x1920")
        
        return final_output_path
        
    except Exception as e:
        print(f"❌ ERROR: {e}")
        import traceback
        traceback.print_exc()
        raise