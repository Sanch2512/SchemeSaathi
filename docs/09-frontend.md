# Phase 9: Plain browser frontend

## 1. What we built in this phase

We built a bilingual SchemeSaathi page using only HTML, CSS, and JavaScript.
Citizens can record a voice question or type when recording is inconvenient.
The browser shows a clear recording state and a visible processing state.
Voice and text are sent to the Phase 8 API without reimplementing any AI logic.
Results show the understood question, grounded answer, and possible scheme cards.
Every card includes the official myScheme URL and an honest semantic-match reason.
Errors explain how to start the backend or allow microphone permission.
Large controls, readable text, keyboard focus, and high contrast improve access.
No build command, framework, stored audio, or browser-side API key is required.

## 2. Files created or changed

| File path | What it does | Why it exists |
|---|---|---|
| `frontend/index.html` | Defines the bilingual inputs, status messages, and results | Gives the page semantic structure |
| `frontend/style.css` | Defines colors, typography, layout, and input controls | Keeps base styling readable |
| `frontend/components.css` | Styles messages, scheme cards, focus, and mobile layout | Keeps both CSS files under 150 lines |
| `frontend/script.js` | Records audio, calls the API, and renders responses | Adds behavior without a framework |
| `docs/09-frontend.md` | Explains the frontend and its tests | Makes the phase interview-ready |

## 3. The concept behind it

The **DOM** is the browser's object version of the HTML page. Think of HTML as a
paper form and the DOM as the live form the browser can change. JavaScript selects
elements by ID, changes their text, hides or shows states, and creates scheme cards.
API text is assigned with `textContent`, not interpreted as HTML, which prevents an
answer from unexpectedly becoming executable page markup.

`fetch()` is the browser's HTTP messenger. A typed question becomes JSON for
`POST /api/ask`. A recording becomes `FormData` for `POST /api/voice-ask`.
The backend's CORS rule allows the frontend origin on port 5500 to read the reply.

`MediaRecorder` is like a small recorder controlled by JavaScript:

1. The first microphone click calls `getUserMedia({audio: true})`.
2. The browser asks the citizen for microphone permission.
3. After permission, `MediaRecorder.start()` collects encoded audio chunks.
4. The second click calls `stop()`, which triggers the recorder's `stop` event.
5. JavaScript joins the chunks into a `Blob` and gives it a browser-appropriate
   `.webm`, `.mp4`, or `.ogg` filename.
6. `FormData` uploads that blob without saving it permanently in the browser.
7. The API temporarily saves it, Whisper transcribes it, and RAG creates an answer.
8. The page shows the transcript, answer, and official scheme links.

For a text click, the page skips steps 1-6, sends the textarea value as JSON, and
uses that typed question in the “What we heard” area.

## 4. Why this approach

We did not use React. This page has one form, one recording control, and one result
view, so a framework and build tool would add concepts without solving a real
problem. Plain DOM functions are easier for a student to explain line by line.

We use `python3 -m http.server` instead of opening `index.html` with `file://`.
Microphone access requires a trustworthy browser context, and browsers treat local
HTTP loopback addresses more consistently than a file page. A file page also has
an unusual `null` origin, which can make CORS and `fetch()` behavior confusing.

CSS was split only because the readable first draft exceeded the 150-line rule.
The HTML still loads both ordinary stylesheets directly; there is no CSS build step.

The scheme card does not invent an eligibility reason. Although Phase 8 returns a
cosine score for auditing, the UI deliberately hides the number and labels the item
only as a possible relevance candidate. A score is not eligibility probability. The
grounded answer explains the context, and the official link lets the citizen verify it.

## 5. Code walkthrough

The most important function is `sendRequest()` in `frontend/script.js`:

1. It receives the API path, `fetch` options, and text fallback.
2. `clearError()` removes an old error before another attempt.
3. `setLoading(true)` shows progress and prevents duplicate clicks.
4. `fetch()` joins the single `API_BASE_URL` constant with the endpoint path.
5. `response.json()` converts backend JSON into a JavaScript object.
6. A non-success HTTP status becomes an error with the backend's clean message.
7. `renderResults()` fills the transcript, answer, and scheme-card containers.
8. The status tells the citizen that another question can be asked.
9. The `catch` block explains how to check the backend after any failure.
10. `finally` always hides loading and enables controls, on success or failure.

## 6. How to run and test this phase

Terminal 1, from the project root:

```bash
source .venv/bin/activate
uvicorn backend.app.main:app --reload
```

Terminal 2, also from the project root:

```bash
python3 -m http.server 5500 --directory frontend
```

Open `http://127.0.0.1:5500` in Chrome, Edge, or Safari. Do not double-click the
HTML file. First type a question and confirm the loading box, answer, cards, and
official links appear. Then press the microphone, allow permission, speak for
5-10 seconds, press Stop, and wait for the transcript and answer.

Expected browser flow:

```text
record -> stop -> loading -> transcript -> answer -> scheme cards
```

The local server returned every frontend file successfully. CORS preflight returned
HTTP 200 with `access-control-allow-origin: http://127.0.0.1:5500`. A real typed
agriculture query completed end to end with HTTP 200 and official myScheme links.
Actual microphone permission must be confirmed manually because it is a browser and
operating-system decision.

## 7. Interview questions

**How does browser recording work?**  
I request microphone permission with `getUserMedia`, feed the stream to
`MediaRecorder`, collect chunks, join them into a Blob, and upload it as FormData.

**Why not open the page with `file://`?**  
I serve it from loopback HTTP because microphone security and CORS origins behave
more consistently there, and it matches the backend's allowed frontend origin.

**What accessibility choices did you make?**  
I used 18-pixel text, 48-156 pixel controls, high contrast, visible keyboard focus,
live status regions, bilingual labels, and reduced-motion support.

**How does the page avoid freezing during Whisper work?**  
I immediately display an accessible loading message and disable duplicate actions,
then restore controls in a `finally` block after the request ends.

**Why is the API URL a constant?**  
I keep the backend address in one place, so changing ports or deployment URLs
requires one edit instead of searching through every request.

## 8. Problems I hit and how I fixed them

(fill this in as you go)
