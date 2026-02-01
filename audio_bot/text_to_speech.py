# audio_bot/text_to_speech.py
import os
from gtts import gTTS
import pyttsx3

def generate_speech(text, output_path, provider="gtts", gender="female", lang="en"):
    """
    Generate speech from text using various TTS providers
    """
    print(f"🔊 Generating speech using {provider}...")
    
    # Create directory if it doesn't exist
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    if provider == "gtts":
        # Using Google Text-to-Speech
        tts = gTTS(text=text, lang=lang, slow=False)
        tts.save(output_path)
        
    elif provider == "pyttsx3":
        # Using pyttsx3 (offline)
        engine = pyttsx3.init()
        
        # Set voice properties
        voices = engine.getProperty('voices')
        if gender == "female":
            for voice in voices:
                if "female" in voice.name.lower():
                    engine.setProperty('voice', voice.id)
                    break
        else:
            for voice in voices:
                if "male" in voice.name.lower():
                    engine.setProperty('voice', voice.id)
                    break
        
        engine.setProperty('rate', 150)  # Speed of speech
        engine.setProperty('volume', 0.9)  # Volume
        
        engine.save_to_file(text, output_path)
        engine.runAndWait()
        
    elif provider == "elevenlabs":
        # Using ElevenLabs API (requires API key)
        try:
            import requests
            
            ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
            if not ELEVENLABS_API_KEY:
                print("⚠️ ElevenLabs API key not found, falling back to gTTS")
                return generate_speech(text, output_path, "gtts", gender, lang)
            
            # Choose voice based on gender
            voice_id = "EXAVITQu4vr4xnSDxMaL" if gender == "male" else "21m00Tcm4TlvDq8ikWAM"
            
            headers = {
                "Accept": "audio/mpeg",
                "Content-Type": "application/json",
                "xi-api-key": ELEVENLABS_API_KEY
            }
            
            data = {
                "text": text,
                "model_id": "eleven_monolingual_v1",
                "voice_settings": {
                    "stability": 0.5,
                    "similarity_boost": 0.5
                }
            }
            
            response = requests.post(
                f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}",
                json=data,
                headers=headers
            )
            
            if response.status_code == 200:
                with open(output_path, 'wb') as f:
                    f.write(response.content)
            else:
                print(f"⚠️ ElevenLabs API error: {response.text}, falling back to gTTS")
                return generate_speech(text, output_path, "gtts", gender, lang)
        
        except ImportError:
            print("⚠️ Requests not installed, falling back to gTTS")
            return generate_speech(text, output_path, "gtts", gender, lang)
    
    else:
        print(f"⚠️ Unsupported TTS provider: {provider}, using gTTS")
        return generate_speech(text, output_path, "gtts", gender, lang)
    
    print(f"✅ Speech saved to {output_path}")
    return output_path