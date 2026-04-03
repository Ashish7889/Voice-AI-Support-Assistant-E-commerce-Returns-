import os
import sys
import torch
import numpy as np
import pyaudio
import wave
import time
from typing import Optional, Callable

# Performance optimization: Silero VAD is very lightweight
class AudioRecorder:
    def __init__(self, 
                 sample_rate: int = 16000, 
                 chunk_size: int = 512, 
                 silence_threshold: float = 0.5,
                 min_silence_duration: float = 1.0):
        self.sample_rate = sample_rate
        self.chunk_size = chunk_size
        self.p = pyaudio.PyAudio()
        
        # Check for input device
        try:
            info = self.p.get_default_input_device_info()
            print(f"[MIC] Using device: {info.get('name')}")
        except Exception as e:
            print(f"[ERROR] No default input device found: {e}")
        
        self.stream = None
        self.silence_threshold = silence_threshold
        self.min_silence_duration = min_silence_duration
        
        # Load Silero VAD
        model, utils = torch.hub.load(repo_or_dir='snakers4/silero-vad',
                                      model='silero_vad',
                                      force_reload=False,
                                      trust_repo=True)
        self.vad_model = model
        self.get_speech_timestamps = utils[0]

    def record_until_silence(self, output_path: str = "temp_query.wav") -> bool:
        """Records from mic and stops when a significant silence is detected after some speech."""
        print("\n[LISTENING] Go ahead, I'm listening...")
        
        self.stream = self.p.open(format=pyaudio.paInt16,
                                  channels=1,
                                  rate=self.sample_rate,
                                  input=True,
                                  frames_per_buffer=self.chunk_size)

        frames = []
        speech_detected = False
        silence_start_time = None
        
        try:
            while True:
                data = self.stream.read(self.chunk_size)
                frames.append(data)
                
                # Convert to torch tensor for VAD
                audio_int16 = np.frombuffer(data, dtype=np.int16)
                audio_float32 = audio_int16.astype(np.float32) / 32768.0
                tensor_data = torch.from_numpy(audio_float32).unsqueeze(0) # Add batch dimension
                
                # Get speech probability
                speech_prob = self.vad_model(tensor_data, self.sample_rate).item()
                
                # Debugging: Show level if there's any signal
                peak = np.max(np.abs(audio_int16))
                if peak > 100: # Threshold to filter out pure noise floor/empty data
                    if len(frames) % 25 == 0: # Print every ~0.8s
                        print(f"DEBUG: Audio Peak: {peak}, Speech Prob: {speech_prob:.4f}")
                
                if speech_prob > self.silence_threshold:
                    if not speech_detected:
                        print("[VOICE DETECTED]")
                        speech_detected = True
                    silence_start_time = None # Reset silence timer
                elif speech_detected:
                    if silence_start_time is None:
                        silence_start_time = time.time()
                    
                    if time.time() - silence_start_time > self.min_silence_duration:
                        print("[STOPPED LISTENING]")
                        break
                
        except KeyboardInterrupt:
            print("\n[CANCELLED]")
            return False
        finally:
            if self.stream:
                self.stream.stop_stream()
                self.stream.close()

        # Save to WAV
        wf = wave.open(output_path, 'wb')
        wf.setnchannels(1)
        wf.setsampwidth(self.p.get_sample_size(pyaudio.paInt16))
        wf.setframerate(self.sample_rate)
        wf.writeframes(b''.join(frames))
        wf.close()
        
        return True

    def __del__(self):
        self.p.terminate()

if __name__ == "__main__":
    recorder = AudioRecorder()
    recorder.record_until_silence("test_mic.wav")
