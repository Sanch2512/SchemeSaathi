const API_BASE_URL = "http://127.0.0.1:8000";
const recordButton = document.querySelector("#record-button");
const recordLabel = document.querySelector("#record-label");
const recordingStatus = document.querySelector("#recording-status");
const textForm = document.querySelector("#text-form");
const queryInput = document.querySelector("#query-input");
const askButton = document.querySelector("#ask-button");
const loadingBox = document.querySelector("#loading-box");
const errorBox = document.querySelector("#error-box");
const resultsSection = document.querySelector("#results");
const transcriptText = document.querySelector("#transcript-text");
const answerText = document.querySelector("#answer-text");
const schemesList = document.querySelector("#schemes-list");
let mediaRecorder = null;
let microphoneStream = null;
let recordedChunks = [];

function showError(message) {
    errorBox.textContent = message;
    errorBox.hidden = false;
}
function clearError() {
    errorBox.hidden = true;
}
function setLoading(isLoading) {
    loadingBox.hidden = !isLoading;
    recordButton.disabled = isLoading;
    queryInput.disabled = isLoading;
    askButton.disabled = isLoading;
}
function createSchemeCard(scheme) {
    const card = document.createElement("article");
    card.className = "scheme-card";
    const name = document.createElement("h3");
    name.textContent = scheme.name;
    const reason = document.createElement("p");
    reason.textContent = "Relevance: retrieved as a possible semantic candidate. " +
        "This is not an eligibility decision; verify the official rules.";
    const link = document.createElement("a");
    link.href = scheme.url;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    link.textContent = "Open official myScheme page";
    card.append(name, reason, link);
    return card;
}
function renderResults(data, fallbackTranscript) {
    transcriptText.textContent = data.transcript || fallbackTranscript;
    answerText.textContent = data.answer;
    schemesList.replaceChildren();
    for (const scheme of data.schemes_used) {
        schemesList.append(createSchemeCard(scheme));
    }
    resultsSection.hidden = false;
    resultsSection.scrollIntoView({ behavior: "smooth", block: "start" });
}
async function sendRequest(path, options, fallbackTranscript) {
    clearError();
    setLoading(true);
    recordingStatus.textContent = "Processing your request. This may take a few seconds.";
    try {
        const response = await fetch(`${API_BASE_URL}${path}`, options);
        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || "The backend could not process this request.");
        }
        renderResults(data, fallbackTranscript);
        recordingStatus.textContent = "Ready for another question.";
    } catch (error) {
        const message = "We could not reach SchemeSaathi. Make sure the backend is " +
            `running at ${API_BASE_URL}. Details: ${error.message}`;
        showError(message);
    } finally {
        setLoading(false);
    }
}
function audioFileExtension(mimeType) {
    if (mimeType.includes("mp4")) {
        return "mp4";
    }
    if (mimeType.includes("ogg")) {
        return "ogg";
    }
    return "webm";
}
async function sendVoiceRecording() {
    const mimeType = mediaRecorder.mimeType || "audio/webm";
    const audioBlob = new Blob(recordedChunks, { type: mimeType });
    const formData = new FormData();
    formData.append("audio", audioBlob, `recording.${audioFileExtension(mimeType)}`);
    microphoneStream.getTracks().forEach((track) => track.stop());
    await sendRequest("/api/voice-ask", { method: "POST", body: formData }, "");
}
async function startRecording() {
    clearError();
    if (!navigator.mediaDevices || !window.MediaRecorder) {
        showError("This browser cannot record audio. Please type your question instead.");
        return;
    }
    try {
        // The browser asks the user before giving this page microphone access.
        microphoneStream = await navigator.mediaDevices.getUserMedia({ audio: true });
        recordedChunks = [];
        mediaRecorder = new MediaRecorder(microphoneStream);
        mediaRecorder.addEventListener("dataavailable", (event) => {
            if (event.data.size > 0) {
                recordedChunks.push(event.data);
            }
        });
        mediaRecorder.addEventListener("stop", sendVoiceRecording);
        mediaRecorder.start();
        recordButton.classList.add("recording");
        recordButton.setAttribute("aria-pressed", "true");
        recordLabel.textContent = "Stop / रोकें";
        recordingStatus.textContent = "Recording now. Tap again when finished.";
        queryInput.disabled = true;
        askButton.disabled = true;
    } catch {
        if (microphoneStream) {
            microphoneStream.getTracks().forEach((track) => track.stop());
        }
        showError("Microphone access was not available. Allow permission in your " +
            "browser, or type your question instead.");
    }
}
function stopRecording() {
    mediaRecorder.stop();
    recordButton.classList.remove("recording");
    recordButton.setAttribute("aria-pressed", "false");
    recordLabel.textContent = "Speak / बोलें";
}
recordButton.addEventListener("click", () => {
    if (mediaRecorder && mediaRecorder.state === "recording") {
        stopRecording();
    } else {
        startRecording();
    }
});
textForm.addEventListener("submit", (event) => {
    event.preventDefault();
    const query = queryInput.value.trim();
    if (!query) {
        showError("Please type a question before searching.");
        return;
    }
    const options = {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query: query }),
    };
    sendRequest("/api/ask", options, query);
});
