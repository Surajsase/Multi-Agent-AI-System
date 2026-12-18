import os
import uuid
import edge_tts
from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from app.framework.llm import get_client

router = APIRouter(prefix="/multimodal", tags=["Multimodal"])

class TTSRequest(BaseModel):
    text: str
    voice: str = "en-US-AriaNeural"

@router.post("/transcribe")
async def transcribe_audio(file: UploadFile = File(...)):
    """
    Transcribes audio to text using Groq's Whisper model via OpenAI compatible client.
    """
    try:
        content = await file.read()
        client = get_client()
        
        # Whisper model requires the file tuple (filename, content)
        transcription = await client.audio.transcriptions.create(
            file=(file.filename, content),
            model="whisper-large-v3",
        )
        return {"text": transcription.text}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/tts")
async def generate_tts(req: TTSRequest):
    """
    Generates Text-to-Speech audio using edge-tts.
    """
    try:
        output_dir = os.path.join("outputs", "audio")
        os.makedirs(output_dir, exist_ok=True)
        output_filename = os.path.join(output_dir, f"{uuid.uuid4()}.mp3")
        
        communicate = edge_tts.Communicate(req.text, req.voice)
        await communicate.save(output_filename)
        
        # Return the file directly
        return FileResponse(output_filename, media_type="audio/mpeg")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
