import asyncio
import os
from typing import AsyncGenerator

class JarvisOrchestrator:
    def __init__(self, llm, tts):
        self.llm = llm
        self.tts = tts
        self.chunk_queue = asyncio.Queue()
        self.full_response = []
        self.is_playing = False

    async def process_query(self, query: str, context: str):
        """Jarvis-mode: Overlap LLM generation and TTS synthesis."""
        print("\n[JARVIS] Processing at high speed...")
        
        # Start the playback task
        playback_task = asyncio.create_task(self.playback_worker())
        
        self.full_response = []
        chunk_idx = 0
        try:
            # LLM starts streaming sentences
            async for sentence in self.sentence_generator(query, context):
                self.full_response.append(sentence)
                chunk_file = f"static/chunk_{chunk_idx}.mp3"
                # print(f"[JARVIS] Synthesizing sentence: {sentence}") # Optional debug
                
                # Synthesize immediately
                await self.tts.synthesize(sentence, chunk_file)
                
                # Put in playback queue
                await self.chunk_queue.put((chunk_file, sentence))
                chunk_idx += 1
                
        finally:
            # Signal end of stream
            await self.chunk_queue.put((None, None))
            await playback_task
            
            print(f"\n[ASSISTANT COMPLETE]: {' '.join(self.full_response)}")

    async def sentence_generator(self, query: str, context: str) -> AsyncGenerator[str, None]:
        # Convert the synchronous generator to async
        for sentence in self.llm.generate_stream(query, context):
            yield sentence
            await asyncio.sleep(0) # Yield control

    async def playback_worker(self):
        """Plays audio chunks in order as they arrive in the queue."""
        while True:
            audio_path, text = await self.chunk_queue.get()
            if audio_path is None:
                break
            
            # Print the sentence as it starts playing for a live feel
            print(f"\n[ASSISTANT]: {text}")
            
            # Use the existing tts.play_audio (synchronous wrapper)
            await asyncio.to_thread(self.tts.play_audio, audio_path)
            
            # Clean up
            try:
                os.remove(audio_path)
            except:
                pass
            
            self.chunk_queue.task_done()
