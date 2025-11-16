import edge_tts
import uuid
import asyncio
import os

DATA_DIR = "data"
os.makedirs(DATA_DIR, exist_ok=True)

loop = asyncio.new_event_loop()
asyncio.set_event_loop(loop)

async def _gen(text, voice="en-IN-NeerjaNeural", rate="+0%"):
    file_path = f"{DATA_DIR}/{uuid.uuid4()}.mp3"
    tts = edge_tts.Communicate(text=text, voice=voice, rate=rate)
    await tts.save(file_path)
    return file_path

def generate_tts(text, voice="en-IN-NeerjaNeural", rate="+0%"):
    return loop.run_until_complete(_gen(text, voice, rate))
