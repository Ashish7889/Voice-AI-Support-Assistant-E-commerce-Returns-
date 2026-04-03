import argparse
import asyncio
import os
import sys
from src.data_manager import DataManager
from src.audio_recorder import AudioRecorder
from src.stt_engine import STTEngine
from src.llm_processor import LLMProcessor
from src.tts_engine import TTSEngine
from src.jarvis_orchestrator import JarvisOrchestrator

async def process_voice_query(audio_path, user_id, data_manager, stt, llm, tts, jarvis=False):
    # 1. Speech to Text
    transcription = stt.transcribe(audio_path)
    if not transcription:
        print("[ERROR] Could not transcribe audio.")
        return
    
    print(f"\n[USER]: {transcription}")
    
    # 2. Retrieval & Context building
    context = data_manager.get_grounding_context(user_id)
    
    if jarvis:
        # Use concurrent processing
        orchestrator = JarvisOrchestrator(llm, tts)
        await orchestrator.process_query(transcription, context)
    else:
        # 3. LLM Processing (Sequential)
        response_text = llm.generate_response(transcription, context)
        print(f"\n[ASSISTANT]: {response_text}")
        
        # 4. Text to Speech
        audio_response_path = "response.mp3"
        await tts.synthesize(response_text, audio_response_path)
        
        # 5. Playback
        tts.play_audio(audio_response_path)

async def main():
    parser = argparse.ArgumentParser(description="Voice AI Support Assistant")
    parser.add_argument("--mic", action="store_true", help="Use real-time microphone input")
    parser.add_argument("--jarvis", action="store_true", help="Enable ultra-low latency streaming mode")
    parser.add_argument("--audio", type=str, help="Path to an audio file for processing")
    parser.add_argument("--user_id", type=str, default="U1", help="ID of the user for personalization")
    parser.add_argument("--api_key", type=str, help="Gemini API Key (optional if GEMINI_API_KEY env is set)")
    
    args = parser.parse_args()
    
    # Initialize components
    data_manager = DataManager()
    stt = STTEngine()
    llm = LLMProcessor(args.api_key)
    tts = TTSEngine()
    
    if args.mic:
        recorder = AudioRecorder()
        temp_audio = "temp_query.wav"
        if recorder.record_until_silence(temp_audio):
            await process_voice_query(temp_audio, args.user_id, data_manager, stt, llm, tts, jarvis=args.jarvis)
    elif args.audio:
        await process_voice_query(args.audio, args.user_id, data_manager, stt, llm, tts, jarvis=args.jarvis)
    else:
        print("Usage: python main.py --mic OR python main.py --audio query.wav")

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nExiting...")
        sys.exit(0)
