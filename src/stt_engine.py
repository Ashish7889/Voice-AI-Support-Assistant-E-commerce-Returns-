from faster_whisper import WhisperModel
import os
import torch

class STTEngine:
    def __init__(self, model_size: str = "base", device: str = "cpu", compute_type: str = "int8"):
        # Auto-detect CUDA
        if torch.cuda.is_available():
            device = "cuda"
            compute_type = "float16"
        
        print(f"[STT] Initializing Faster-Whisper model ({model_size}) on {device}...")
        self.model = WhisperModel(model_size, device=device, compute_type=compute_type)

    def transcribe(self, audio_path: str) -> str:
        if not os.path.exists(audio_path):
            return ""
        
        print(f"[STT] Transcribing {audio_path}...")
        segments, info = self.model.transcribe(audio_path, beam_size=5)
        
        full_text = ""
        for segment in segments:
            full_text += segment.text + " "
        
        return full_text.strip()

if __name__ == "__main__":
    stt = STTEngine()
    result = stt.transcribe("test_mic.wav")
    print(f"[STT RESULT]: {result}")
