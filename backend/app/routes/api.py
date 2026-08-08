import shutil
import tempfile
from pathlib import Path

from fastapi import APIRouter, File, Request, UploadFile

from backend.app.models.schemas import (
    AskRequest,
    AskResponse,
    HealthResponse,
    VoiceAskResponse,
)
from backend.app.services.generation import answer_query
from backend.app.services.transcription import transcribe_audio


router = APIRouter(prefix="/api")


@router.get("/health", response_model=HealthResponse)
def health_check(request: Request):
    return {
        "status": "ok",
        "index_loaded": request.app.state.index_loaded,
        "embedding_model_loaded": request.app.state.embedding_model_loaded,
        "whisper_model_loaded": request.app.state.whisper_model_loaded,
        "stt_provider": request.app.state.stt_provider,
        "stt_provider_ready": request.app.state.stt_provider_ready,
        "llm_configured": request.app.state.llm_configured,
        "startup_errors": request.app.state.startup_errors,
    }


@router.post("/ask", response_model=AskResponse)
def ask_question(request_body: AskRequest):
    return answer_query(request_body.query)


@router.post("/voice-ask", response_model=VoiceAskResponse)
def ask_with_voice(audio: UploadFile = File(...)):
    file_suffix = Path(audio.filename or "").suffix.lower()
    if not file_suffix:
        file_suffix = ".unknown"

    temporary_path = None
    try:
        # delete=False lets Whisper reopen the file after this block closes it.
        with tempfile.NamedTemporaryFile(
            prefix="schemesaathi_",
            suffix=file_suffix,
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            shutil.copyfileobj(audio.file, temporary_file)

        transcription = transcribe_audio(str(temporary_path))
        generated_answer = answer_query(transcription["text"])
        return {
            "transcript": transcription["text"],
            "detected_language": transcription["language"],
            "answer": generated_answer["answer"],
            "schemes_used": generated_answer["schemes_used"],
        }
    finally:
        audio.file.close()
        # Citizen audio is private and is not needed after transcription.
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()
