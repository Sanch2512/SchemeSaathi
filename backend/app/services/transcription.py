import shutil
import sys
from pathlib import Path

try:
    import whisper
except ImportError as error:
    print(
        "ERROR: Whisper is missing. Activate the virtual environment and run: "
        "python -m pip install -r backend/requirements.txt",
        file=sys.stderr,
    )
    raise SystemExit(1) from error

from backend.app.config import get_stt_settings, get_whisper_model_name
from backend.app.services.sarvam_transcription import transcribe_with_sarvam


SUPPORTED_EXTENSIONS = {
    ".aac", ".aiff", ".amr", ".flac", ".m4a", ".mp3", ".mp4",
    ".mpeg", ".mpga", ".ogg", ".opus", ".wav", ".webm", ".wma",
}

# App startup or the first CLI call fills this; later calls reuse the model.
loaded_whisper_model = None


def load_whisper_model():
    global loaded_whisper_model

    if loaded_whisper_model is not None:
        return loaded_whisper_model

    model_name = get_whisper_model_name()
    print(f"Loading Whisper model: {model_name}", flush=True)
    try:
        # CPU is explicit because MPS is unavailable in this project environment.
        loaded_whisper_model = whisper.load_model(model_name, device="cpu")
    except Exception as error:
        raise RuntimeError(
            f"Could not load the Whisper '{model_name}' model. The first run "
            "needs internet to download it. Check your connection and retry."
        ) from error
    return loaded_whisper_model


def validate_audio_file(file_path):
    if not isinstance(file_path, str) or not file_path.strip():
        raise ValueError("Audio file path must be a non-empty string.")

    audio_path = Path(file_path).expanduser().resolve()
    if not audio_path.exists():
        raise FileNotFoundError(f"Audio file not found: {audio_path}")
    if not audio_path.is_file():
        raise ValueError(f"Audio path is not a file: {audio_path}")
    if audio_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
        supported_text = ", ".join(sorted(SUPPORTED_EXTENSIONS))
        raise ValueError(
            f"Unsupported audio type '{audio_path.suffix}'. "
            f"Supported types: {supported_text}"
        )
    if audio_path.stat().st_size == 0:
        raise ValueError(f"Audio file is empty: {audio_path}")
    return audio_path


def transcribe_with_whisper(audio_path):
    if shutil.which("ffmpeg") is None:
        raise RuntimeError(
            "FFmpeg is required for local Whisper. On macOS, install it with: "
            "brew install ffmpeg"
        )
    whisper_model = load_whisper_model()
    try:
        result = whisper_model.transcribe(
            str(audio_path),
            task="transcribe",
            fp16=False,
        )
    except RuntimeError as error:
        raise ValueError(
            f"Could not read '{audio_path.name}'. The file may be corrupt or "
            "use an unsupported audio codec. Try exporting it as WAV or MP3."
        ) from error

    transcript_text = result.get("text", "").strip()
    detected_language = result.get("language", "unknown")
    if not transcript_text:
        raise ValueError(
            "No speech was detected. Record a clearer clip with less silence "
            "and background noise, then try again."
        )

    return {
        "provider": "whisper",
        "text": transcript_text,
        "language": detected_language,
    }


def transcribe_audio(file_path: str):
    audio_path = validate_audio_file(file_path)
    settings = get_stt_settings()

    if settings["provider"] == "whisper":
        return transcribe_with_whisper(audio_path)
    return transcribe_with_sarvam(audio_path, settings["api_key"])


def main():
    if len(sys.argv) != 2:
        print(
            "Usage: python -m backend.app.services.transcription sample.wav",
            file=sys.stderr,
        )
        raise SystemExit(1)

    try:
        result = transcribe_audio(sys.argv[1])
    except (FileNotFoundError, RuntimeError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)

    print(f"\nProvider: {result['provider']}")
    print(f"Transcript: {result['text']}")
    print(f"Detected language: {result['language']}")


if __name__ == "__main__":
    main()
