from gtts import gTTS
import uuid
import os

DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)

def generate_tts(text, voice=None, rate=None):
    """
    Fallback TTS using Google Translate API (gTTS).
    This is slower and more robotic but VERY reliable.
    """
    try:
        filename = f"{uuid.uuid4()}.mp3"
        file_path = os.path.join(DATA_DIR, filename)
        
        # gTTS arguments are simple: text and language
        tts = gTTS(text=text, lang='en', tld='co.in') # 'co.in' gives an Indian accent
        tts.save(file_path)
        
        return file_path
    except Exception as e:
        print(f"gTTS Failed: {e}")
        raise e

