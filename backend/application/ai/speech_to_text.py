from faster_whisper import WhisperModel


model = WhisperModel("tiny", device="cpu")

def transcribe_audio(path):
    segments, info = model.transcribe(path)

    text = ""
    for seg in segments:
        text += seg.text + " "

    return text.strip()
