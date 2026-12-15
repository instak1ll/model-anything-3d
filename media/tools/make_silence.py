"""Write a silent stereo WAV for the demo video (the system ffmpeg has no lavfi)."""
from pathlib import Path
import wave

WORK = Path(__file__).resolve().parents[1] / "_work"
WORK.mkdir(parents=True, exist_ok=True)
seconds = 12.4
rate = 48000
channels = 2
width = 2
frames = int(seconds * rate)
with wave.open(str(WORK / "silence.wav"), "wb") as wav:
    wav.setnchannels(channels)
    wav.setsampwidth(width)
    wav.setframerate(rate)
    wav.writeframes(b"\x00" * (frames * channels * width))
print("silence:", WORK / "silence.wav")
