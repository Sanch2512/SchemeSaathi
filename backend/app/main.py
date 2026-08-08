from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from backend.app.config import get_llm_settings, get_stt_settings
from backend.app.routes.api import router
from backend.app.services.retrieval import load_index
from backend.app.services.transcription import load_whisper_model


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.index_loaded = False
    app.state.embedding_model_loaded = False
    app.state.whisper_model_loaded = False
    app.state.stt_provider = "unknown"
    app.state.stt_provider_ready = False
    app.state.llm_configured = False
    app.state.startup_errors = []

    try:
        resources = load_index()
        app.state.index_loaded = resources["index"] is not None
        app.state.embedding_model_loaded = resources["embedding_model"] is not None
    except (FileNotFoundError, RuntimeError, ValueError) as error:
        app.state.startup_errors.append(f"Retrieval: {error}")

    try:
        stt_settings = get_stt_settings()
        app.state.stt_provider = stt_settings["provider"]
        if stt_settings["provider"] == "whisper":
            load_whisper_model()
            app.state.whisper_model_loaded = True
        app.state.stt_provider_ready = True
    except (RuntimeError, ValueError) as error:
        app.state.startup_errors.append(f"Speech-to-text: {error}")

    try:
        get_llm_settings()
        app.state.llm_configured = True
    except ValueError as error:
        app.state.startup_errors.append(f"LLM: {error}")

    yield


app = FastAPI(
    title="SchemeSaathi API",
    description="Find government schemes using text or voice.",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)

# These are the local addresses used when serving the frontend during development.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5500", "http://127.0.0.1:5500"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.exception_handler(RequestValidationError)
async def validation_error_handler(
    request: Request,
    error: RequestValidationError,
):
    messages = []
    for issue in error.errors():
        messages.append(issue["msg"])
    return JSONResponse(
        status_code=422,
        content={"error": "Invalid request.", "details": messages},
    )


@app.exception_handler(ValueError)
@app.exception_handler(FileNotFoundError)
@app.exception_handler(RuntimeError)
async def expected_error_handler(request: Request, error: Exception):
    status_code = 400
    if isinstance(error, (FileNotFoundError, RuntimeError)):
        status_code = 503
    return JSONResponse(
        status_code=status_code,
        content={"error": str(error)},
    )


@app.exception_handler(Exception)
async def unexpected_error_handler(request: Request, error: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "error": "Unexpected server error. Check the backend terminal and retry."
        },
    )
