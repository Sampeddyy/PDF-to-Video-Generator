# video_fetcher.py - UPDATED with better Freesound search
import os
import random
import requests
import time
from config import PIXABAY_API_KEY, FREESOUND_API_KEY

PIXABAY_VIDEO_ENDPOINT = "https://pixabay.com/api/videos/"
FREESOUND_SEARCH_ENDPOINT = "https://freesound.org/apiv2/search/text/"
FREESOUND_DOWNLOAD_BASE = "https://freesound.org/apiv2/sounds"

def fetch_random_video(output_path, query="people", min_duration=15):
    print(f"🎬 Fetching video from Pixabay with query: '{query}'...")
    
    queries = [query, "nature", "city", "background", "abstract", "landscape", "ocean", "sky"]
    
    for q in queries:
        print(f"🔍 Trying query: '{q}'")
        params = {
            "key": PIXABAY_API_KEY,
            "q": q,
            "video_type": "film",
            "per_page": 50,
            "min_duration": min_duration
        }
        
        try:
            res = requests.get(PIXABAY_VIDEO_ENDPOINT, params=params, timeout=10)
            res.raise_for_status()
            data = res.json()
            hits = data.get("hits", [])
            
            # Filter by duration
            filtered = [hit for hit in hits if hit.get("duration", 0) >= min_duration]
            
            if filtered:
                selected = random.choice(filtered)
                video_url = selected["videos"]["large"]["url"]
                print(f"✅ Found video: {selected.get('tags', 'No tags')[:50]}...")
                print(f"⬇ Downloading: {video_url}")
                
                video_data = requests.get(video_url, timeout=30)
                video_data.raise_for_status()
                
                with open(output_path, "wb") as f:
                    f.write(video_data.content)
                
                print(f"✅ Video saved to {output_path}")
                return True
                
        except Exception as e:
            print(f"⚠️ Query '{q}' failed: {e}")
            continue
    
    raise RuntimeError("❌ No suitable video found on Pixabay after trying multiple queries.")

def fetch_random_music(output_path, mood="uplifting", min_duration=30):
    print(f"🎶 Searching Freesound for '{mood}' music (≥ {min_duration}s)...")
    
    if not FREESOUND_API_KEY:
        print("⚠️ FREESOUND_API_KEY not set, skipping background music")
        return False
    
    # Map moods to better search terms
    mood_keywords = {
        "uplifting": ["uplifting", "inspirational", "happy", "positive", "optimistic", "joyful"],
        "calm": ["calm", "peaceful", "relaxing", "meditation", "ambient", "soft"],
        "epic": ["epic", "dramatic", "cinematic", "orchestral", "powerful", "heroic"],
        "energetic": ["energetic", "upbeat", "fast", "exciting", "driving", "pulse"],
        "emotional": ["emotional", "melancholic", "sad", "sentimental", "touching", "heartfelt"],
        "happy": ["happy", "cheerful", "fun", "playful", "bright", "sunny"]
    }
    
    # Get keywords for the mood
    keywords = mood_keywords.get(mood, [mood])
    
    headers = {"Authorization": f"Token {FREESOUND_API_KEY}"}
    
    for keyword in keywords:
        print(f"🔍 Trying keyword: '{keyword}'")
        
        params = {
            "query": f"{keyword} music background instrumental",
            "filter": f"duration:[{min_duration} TO 300]",
            "fields": "id,name,duration,previews,username",
            "page_size": 30,
            "sort": "rating",
            "type": "wav|mp3|ogg"
        }
        
        try:
            res = requests.get(FREESOUND_SEARCH_ENDPOINT, headers=headers, params=params, timeout=10)
            res.raise_for_status()
            data = res.json()
            results = data.get("results", [])
            
            if results:
                print(f"✅ Found {len(results)} tracks")
                
                # Filter for longer tracks and good quality
                suitable_tracks = [
                    track for track in results 
                    if track.get("duration", 0) >= min_duration
                    and track.get("previews", {}).get("preview-hq-mp3")
                ]
                
                if suitable_tracks:
                    selected = random.choice(suitable_tracks)
                    track_id = selected["id"]
                    track_name = selected.get("name", f"Track {track_id}")
                    username = selected.get("username", "Unknown")
                    
                    print(f"🎵 Selected: '{track_name}' by {username} ({selected.get('duration', 0):.1f}s)")
                    
                    # Get download URL
                    sound_url = f"https://freesound.org/apiv2/sounds/{track_id}/"
                    sound_res = requests.get(sound_url, headers=headers, timeout=10)
                    sound_res.raise_for_status()
                    sound_data = sound_res.json()
                    
                    # Try to get preview URL
                    preview_url = sound_data.get("previews", {}).get("preview-hq-mp3")
                    if not preview_url:
                        preview_url = sound_data.get("previews", {}).get("preview-lq-mp3")
                    
                    if preview_url:
                        print(f"⬇ Downloading from: {preview_url}")
                        track_res = requests.get(preview_url, timeout=30)
                        track_res.raise_for_status()
                        
                        with open(output_path, "wb") as f:
                            f.write(track_res.content)
                        
                        print(f"✅ Saved background music to {output_path}")
                        return True
                    else:
                        print(f"⚠️ No preview URL for track {track_id}")
                else:
                    print(f"⚠️ No suitable tracks found for '{keyword}'")
            else:
                print(f"⚠️ No results for '{keyword}'")
                
        except Exception as e:
            print(f"⚠️ Error searching for '{keyword}': {e}")
            continue
    
    print("❌ No matching music found on Freesound after trying multiple keywords.")
    print("💡 Tips:")
    print("   1. Check your Freesound API key in .env file")
    print("   2. Try different moods in the app settings")
    print("   3. Freesound may be temporarily unavailable")
    
    # Don't raise error, just return False
    return False

# Alternative music source if Freesound fails
def download_fallback_music(output_path, mood="uplifting"):
    """Download royalty-free music from other sources"""
    print("🎵 Using fallback music...")
    
    # Some public domain/CC0 music URLs
    fallback_tracks = {
        "uplifting": "https://assets.mixkit.co/music/preview/mixkit-tech-house-vibes-130.mp3",
        "calm": "https://assets.mixkit.co/music/preview/mixkit-deep-urban-623.mp3",
        "epic": "https://assets.mixkit.co/music/preview/mixkit-driving-ambition-32.mp3",
        "energetic": "https://assets.mixkit.co/music/preview/mixkit-summer-bossa-491.mp3",
        "emotional": "https://assets.mixkit.co/music/preview/mixkit-memory-lane-001-961.mp3",
        "happy": "https://assets.mixkit.co/music/preview/mixkit-sunny-happy-522.mp3"
    }
    
    url = fallback_tracks.get(mood, fallback_tracks["uplifting"])
    
    try:
        print(f"⬇ Downloading fallback music: {url}")
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        with open(output_path, "wb") as f:
            f.write(response.content)
        
        print(f"✅ Saved fallback music to {output_path}")
        return True
        
    except Exception as e:
        print(f"⚠️ Failed to download fallback music: {e}")
        return False