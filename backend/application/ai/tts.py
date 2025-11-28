import edge_tts
import uuid
import asyncio
import os

DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)

loop = asyncio.new_event_loop()
asyncio.set_event_loop(loop)

async def _gen(text, voice="en-IN-NeerjaNeural", rate="+0%"):
    rate = 4
    pitch = -13
    
    rate  = int(rate)
    pitch = int(pitch)
    file_path = f"{DATA_DIR}/{uuid.uuid4()}.mp3"
    rate_str = f"{rate:+d}%"
    pitch_str = f"{pitch:+d}Hz"
    communicate = edge_tts.Communicate(text, voice=voice, rate=rate_str, pitch=pitch_str)

    await communicate.save(file_path)
    return file_path

def generate_tts(text, voice="en-IN-NeerjaNeural", rate="+0%"):
    return loop.run_until_complete(_gen(text, voice, rate))
