def normalize_language_code(language_code):
    if not language_code:
        return "unknown"
    return language_code.split("-")[0].lower()


def transcribe_with_sarvam(audio_path, api_key):
    try:
        from sarvamai import SarvamAI
        from sarvamai.core.api_error import ApiError
    except ImportError as error:
        raise RuntimeError(
            "The Sarvam SDK is missing. Activate the virtual environment and "
            "run: python -m pip install -r backend/requirements.txt"
        ) from error

    client = SarvamAI(api_subscription_key=api_key)
    try:
        with audio_path.open("rb") as audio_file:
            response = client.speech_to_text.transcribe(
                file=audio_file,
                language_code="unknown",
                model="saaras:v3",
                mode="codemix",
            )
    except ApiError as error:
        error_text = str(error).lower()
        status_code = getattr(error, "status_code", None)
        if status_code == 402 or "credit" in error_text or "balance" in error_text:
            raise RuntimeError(
                "Sarvam credits are exhausted. Add credits in the Sarvam "
                "dashboard, or set STT_PROVIDER=whisper for free local use."
            ) from error
        if status_code in {401, 403}:
            raise RuntimeError(
                "Sarvam rejected the API key. Check SARVAM_API_KEY in "
                "backend/.env and confirm the key is active."
            ) from error
        if status_code == 429:
            raise RuntimeError(
                "Sarvam rate limit reached. Wait and retry, check remaining "
                "credits, or set STT_PROVIDER=whisper."
            ) from error
        raise RuntimeError(
            "Sarvam transcription failed. Check the audio format, internet "
            "connection, account credits, and API dashboard."
        ) from error
    except Exception as error:
        raise RuntimeError(
            "Could not contact Sarvam. Check your internet connection and retry, "
            "or set STT_PROVIDER=whisper for offline use."
        ) from error

    transcript_text = (response.transcript or "").strip()
    if not transcript_text:
        raise ValueError(
            "Sarvam detected no speech. Record a clearer clip with less noise "
            "and try again."
        )

    return {
        "provider": "sarvam",
        "text": transcript_text,
        "language": normalize_language_code(response.language_code),
    }
