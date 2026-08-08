# Phase 7: Provider-configurable speech-to-text

## 1. What we built in this phase

We added one `transcribe_audio()` interface with two speech providers.
Local Whisper `base` is the default because it is free, offline, and already fast enough.
Sarvam Saaras v3 is an optional API path designed for Indian and code-mixed speech.
Both paths return provider, transcript text, and the same normalized language code.
FastAPI loads Whisper once during application startup instead of per request.
Sarvam uses auto language detection and `codemix` output for Hinglish.
The CLI prints the selected provider, transcript, and language.
Missing keys, exhausted credits, bad audio, and unsupported files have clear errors.

## 2. Files created or changed

| File path | What it does | Why it exists |
|---|---|---|
| `backend/app/services/transcription.py` | Validates audio, routes providers, caches Whisper, and provides the CLI | Keeps one public STT interface |
| `backend/app/services/sarvam_transcription.py` | Makes the Saaras v3 SDK request and handles API errors | Keeps the main service below 150 lines |
| `backend/app/config.py` | Reads `STT_PROVIDER`, Whisper size, and Sarvam key | Keeps provider choice and secrets outside code |
| `backend/.env.example` | Documents both STT configurations with a dummy key | Makes setup reproducible and safe |
| `backend/requirements.txt` | Adds stable `sarvamai~=0.1.28` | Installs the official Sarvam client |
| `docs/07-speech-to-text.md` | Records concepts, evidence, cost, and limitations | Makes this phase interview-ready |

## 3. The concept behind it

**Automatic speech recognition (ASR)** converts an audio waveform into text. It is like a listener writing down what a citizen says. Whisper runs that listener locally; Sarvam sends the clip to a specialized remote listener.

Whisper is a multilingual sequence-to-sequence Transformer trained with large-scale weak supervision. Unlike older language-specific ASR pipelines, one model can detect a language and transcribe it. Voice genuinely matters here because citizens may speak Hindi comfortably but struggle to type long questions, spell formal scheme names, or navigate English forms.

Hinglish is difficult because the speaker switches languages inside one sentence. Whisper may choose one dominant language, mix scripts unpredictably, or mishear English words. Sarvam's `codemix` mode is designed to keep English words in English while writing Indic words naturally.

A consistent return shape is a software contract:

```text
{"provider": "...", "text": "...", "language": "hi"}
```

The future API and RAG layer can always read `text` and `language` without knowing which STT engine ran. Only this service understands provider-specific SDK fields.

## 4. Why this approach

| Factor | Whisper `base` | Sarvam `saaras:v3` |
|---|---|---|
| Hindi/Hinglish | General multilingual model; code-mixing is a weakness | Built for 22 Indian languages plus English; `codemix` mode |
| Measured speed | 1.14 s first call, then 0.44 s for a clean 10 s clip on this M3 CPU | Network/API dependent; not yet measured in this project |
| Cost | Free forever after local download | ₹30/hour = ₹0.50/min, billed per second |
| New-user credit | Not applicable | ₹100, theoretically about 200 STT minutes |
| Offline | Yes | No |
| Privacy | Audio stays on the laptop | Audio is uploaded to Sarvam |
| Clip limit here | Whisper handles longer audio in 30 s windows | REST endpoint accepts up to 30 s |

Sarvam's current price is ₹0.50/min, not the older ₹1.50/min figure. Credits can also be consumed by other Sarvam APIs, so 200 minutes is only a theoretical maximum. Sources: [Sarvam pricing](https://docs.sarvam.ai/api/getting-started/pricing) and [Saaras v3 docs](https://docs.sarvam.ai/api/getting-started/models/saaras).

Whisper remains default because it is shippable on an 8 GB laptop, works without internet, protects audio privacy, costs nothing, matches the resume claim, and already runs faster than real time. Sarvam is available when Indian-accent and Hinglish quality matters more than cost and offline use.

We kept original Whisper instead of `faster-whisper`. CTranslate2 INT8 may reduce CPU time and memory, but our measured latency is already under one second for a clean 10-second clip. Another inference stack is not justified until real phone tests show a bottleneck.

## 5. Code walkthrough

The most important function is `transcribe_audio()`:

1. `validate_audio_file()` checks that the path exists, is non-empty, and uses a supported extension.
2. `get_stt_settings()` reads `STT_PROVIDER`, defaulting to `whisper`.
3. If Whisper is selected, `transcribe_with_whisper()` reuses the model loaded by
   FastAPI startup; the standalone CLI loads it on its first call.
4. Otherwise, it passes the same validated path and secret key to `transcribe_with_sarvam()`.
5. Both branches return the same keys: `provider`, `text`, and `language`.

The verified current Sarvam SDK call is:

```python
response = client.speech_to_text.transcribe(
    file=audio_file,
    language_code="unknown",
    model="saaras:v3",
    mode="codemix",
)
```

The installed SDK confirms these exact keyword names. `unknown` enables detection; forcing `hi-IN` would skip detection. Sarvam returns BCP-47 such as `hi-IN`, which we normalize to Whisper-style `hi`.

## 6. How to run and test this phase

Whisper needs FFmpeg. It is already installed here; on another Mac:

```bash
brew install ffmpeg
```

Default local test:

```bash
source .venv/bin/activate
python -m backend.app.services.transcription sample.wav
```

Expected shape:

```text
Loading Whisper model: base
Provider: whisper
Transcript: ...
Detected language: hi
```

To use Sarvam, create a key in the [Sarvam dashboard](https://dashboard.sarvam.ai/), then edit `backend/.env`:

```text
STT_PROVIDER=sarvam
SARVAM_API_KEY=your_real_key
```

Run the same CLI command. Use a clip of 30 seconds or less. No Sarvam key was configured during this phase, so no Sarvam transcript or speed result is fabricated. The SDK signature, shared response conversion, missing-key error, and credits-exhausted error were tested locally.

`backend/.env` remains Git-ignored. If Sarvam credits run out, either add credits in its dashboard or set `STT_PROVIDER=whisper` to return to free offline transcription.

## 7. Interview questions

**Why use a provider abstraction for STT?**  
I keep free offline Whisper as the reliable default while allowing an India-focused API without changing routes, RAG code, or frontend response handling.

**Why must both providers return the same shape?**  
It prevents provider-specific conditions from spreading through the application. Downstream code always reads the same transcript and language fields.

**Why use `language_code="unknown"` for Sarvam?**  
The requirement needs detected language. Sarvam's docs say a fixed code like `hi-IN` skips detection, so I use `unknown` and normalize its result.

**Is Sarvam definitely more accurate than Whisper in this project?**  
Not yet proven. Sarvam is designed for Indian and code-mixed speech, but I need the same labelled phone recordings through both providers before making a measured accuracy claim.

**Why is Whisper still the default?**  
It is free, offline, private, already fast on this laptop, and keeps the product usable after API credits expire.

## 8. Problems I hit and how I fixed them

(fill this in as you go)
