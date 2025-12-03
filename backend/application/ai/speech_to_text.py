from faster_whisper import WhisperModel
from pydub import AudioSegment

from application.config import LocalDevelopmentConfig


model = WhisperModel("base", device="cpu", compute_type="int8")

def transcribe_audio(audio_path):

    wav_path = audio_path.replace(".webm", ".wav")
    audio = AudioSegment.from_file(audio_path).set_channels(1).set_frame_rate(16000)
    audio.export(wav_path, format="wav")

    result = model.transcribe(wav_path, language="en")
    segments, info = result              
    text = ""
    for segment in segments:
        text += segment.text + " "

    raw_text = text.strip()
    print("TRANSCRIPT:", raw_text)
   
    return raw_text
    