import edge_tts
import asyncio
import os
import pygame

class TTSEngine:
    def __init__(self, voice="en-US-AvaNeural"):
        self.voice = voice
        # Initialize pygame for audio playback
        pygame.mixer.init()

    async def synthesize(self, text, output_path="response.mp3"):
        if not text:
            return None
        
        print(f"[TTS] Synthesizing speech for: {text[:50]}...")
        communicate = edge_tts.Communicate(text, self.voice)
        await communicate.save(output_path)
        return output_path

    def play_audio(self, audio_path):
        if not os.path.exists(audio_path):
            return
            
        print(f"[PLAYING] {audio_path}")
        pygame.mixer.music.load(audio_path)
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            pygame.time.Clock().tick(10)

if __name__ == "__main__":
    tts = TTSEngine()
    asyncio.run(tts.synthesize("Hello! This is your Voice AI Support Assistant test.", "test_voice.mp3"))
    tts.play_audio("test_voice.mp3")
