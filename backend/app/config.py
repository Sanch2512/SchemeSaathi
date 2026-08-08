import os
from pathlib import Path

from dotenv import load_dotenv


BACKEND_DIR = Path(__file__).resolve().parents[1]
ENV_PATH = BACKEND_DIR / ".env"

# Loading one known file avoids depending on the terminal's current folder.
load_dotenv(ENV_PATH)

PROVIDER_SETTINGS = {
    "groq": {
        "api_key_name": "GROQ_API_KEY",
        "model_name": "GROQ_MODEL",
        "default_model": "llama-3.3-70b-versatile",
        "base_url": "https://api.groq.com/openai/v1",
    },
    "openai": {
        "api_key_name": "OPENAI_API_KEY",
        "model_name": "OPENAI_MODEL",
        "default_model": "gpt-4.1-mini",
        "base_url": "https://api.openai.com/v1",
    },
    "gemini": {
        "api_key_name": "GEMINI_API_KEY",
        "model_name": "GEMINI_MODEL",
        "default_model": "gemini-3.6-flash",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
    },
}


def get_llm_settings():
    provider = os.getenv("LLM_PROVIDER", "groq").strip().lower()
    if provider not in PROVIDER_SETTINGS:
        valid_providers = ", ".join(PROVIDER_SETTINGS)
        raise ValueError(
            f"Unknown LLM_PROVIDER '{provider}'. Use one of: {valid_providers}."
        )

    selected_settings = PROVIDER_SETTINGS[provider]
    api_key_name = selected_settings["api_key_name"]
    api_key = os.getenv(api_key_name, "").strip()
    if not api_key or api_key.startswith("your_"):
        raise ValueError(
            f"{api_key_name} is missing. Copy backend/.env.example to "
            f"backend/.env and add your {provider} API key."
        )

    model_environment_name = selected_settings["model_name"]
    model = os.getenv(
        model_environment_name,
        selected_settings["default_model"],
    ).strip()
    if not model:
        raise ValueError(f"{model_environment_name} cannot be empty.")

    return {
        "provider": provider,
        "api_key": api_key,
        "model": model,
        "base_url": selected_settings["base_url"],
    }


def get_whisper_model_name():
    model_name = os.getenv("WHISPER_MODEL", "base").strip().lower()
    supported_models = {"tiny", "base", "small"}
    if model_name not in supported_models:
        valid_models = ", ".join(sorted(supported_models))
        raise ValueError(
            f"Unknown WHISPER_MODEL '{model_name}'. Use one of: {valid_models}."
        )
    return model_name


def get_stt_settings():
    provider = os.getenv("STT_PROVIDER", "whisper").strip().lower()
    if provider not in {"whisper", "sarvam"}:
        raise ValueError(
            f"Unknown STT_PROVIDER '{provider}'. Use one of: whisper, sarvam."
        )

    settings = {"provider": provider}
    if provider == "whisper":
        settings["model"] = get_whisper_model_name()
        return settings

    api_key = os.getenv("SARVAM_API_KEY", "").strip()
    if not api_key or api_key.startswith("your_"):
        raise ValueError(
            "SARVAM_API_KEY is missing. Add it to backend/.env, or set "
            "STT_PROVIDER=whisper to use free local transcription."
        )

    settings["api_key"] = api_key
    settings["model"] = "saaras:v3"
    return settings
