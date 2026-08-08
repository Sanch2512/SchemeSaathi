from pydantic import BaseModel, Field, field_validator


class AskRequest(BaseModel):
    query: str = Field(min_length=1)

    @field_validator("query")
    @classmethod
    def query_must_contain_text(cls, query):
        cleaned_query = query.strip()
        if not cleaned_query:
            raise ValueError("Query cannot contain only spaces.")
        return cleaned_query


class SchemeReference(BaseModel):
    scheme_id: str
    name: str
    url: str
    similarity_score: float


class AskResponse(BaseModel):
    answer: str
    schemes_used: list[SchemeReference]


class VoiceAskResponse(BaseModel):
    transcript: str
    detected_language: str
    answer: str
    schemes_used: list[SchemeReference]


class HealthResponse(BaseModel):
    status: str
    index_loaded: bool
    embedding_model_loaded: bool
    whisper_model_loaded: bool
    stt_provider: str
    stt_provider_ready: bool
    llm_configured: bool
    startup_errors: list[str]
