import shutil
import uuid
import os
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from src.data_manager import DataManager
from src.stt_engine import STTEngine
from src.llm_processor import LLMProcessor
from src.tts_engine import TTSEngine

app = FastAPI(title="Voice AI Support Assistant API")

# Setup static files directory for audio responses
os.makedirs("static", exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Initialize shared components (one-time)
data_manager = DataManager()
stt = STTEngine()
llm = LLMProcessor()
tts = TTSEngine()

@app.post("/process")
async def process_voice_query_api(
    user_id: str = Form("U1"),
    file: UploadFile = File(...)
):
    # 1. Save uploaded file temporarily
    request_id = str(uuid.uuid4())
    temp_input_path = f"static/input_{request_id}.wav"
    with open(temp_input_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # 2. Transcribe
    transcription = stt.transcribe(temp_input_path)
    if not transcription:
        raise HTTPException(status_code=400, detail="Could not transcribe audio.")
    
    # 3. Grounded LLM Response
    context = data_manager.get_grounding_context(user_id)
    response_text = llm.generate_response(transcription, context)
    
    # 4. Synthesize Response Audio
    temp_output_path = f"static/response_{request_id}.mp3"
    await tts.synthesize(response_text, temp_output_path)
    
    # 5. Build full URL for the client
    # NOTE: In production, use the actual server domain
    audio_url = f"/static/response_{request_id}.mp3"
    
    return {
        "user_query": transcription,
        "assistant_response": response_text,
        "audio_url": audio_url
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
