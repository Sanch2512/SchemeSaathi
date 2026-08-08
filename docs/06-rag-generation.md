# Phase 6: Grounded RAG generation

## 1. What we built in this phase

We added the LLM layer that turns five retrieved schemes into one simple answer.
`answer_query()` always retrieves `top_k=5` because evaluation measured 84% Top-5 versus 74% Top-3.
The prompt lets the model use only those five records and requires official URLs.
It tells the model to refuse when none of the five schemes fits instead of guessing.
English, Devanagari Hindi, and Roman Hindi/Hinglish answers follow the query's language and script.
Groq is the default provider, while OpenAI and Gemini remain configurable alternatives.
Three real Groq calls tested Hinglish, English, and an unsupported request.
The unsupported Mars-holiday request correctly returned a refusal.

## 2. Files created or changed

| File path | What it does | Why it exists |
|---|---|---|
| `backend/app/config.py` | Loads provider, key, model, and base URL from `.env` | Keeps secrets out of code and supports three providers |
| `backend/.env.example` | Documents provider-specific settings with dummy keys | Shows safe local setup |
| `backend/app/services/generation.py` | Retrieves five schemes and asks the LLM for a grounded answer | Adds the generation part of RAG |
| `docs/05-evaluation.md` | Locks the final MiniLM retrieval decision | Preserves the evidence behind Top-5 generation |
| `docs/06-rag-generation.md` | Explains and records this phase | Makes the RAG design interview-ready |

## 3. The concept behind it

**RAG** means retrieval-augmented generation. Imagine an open-book exam: retrieval selects five likely textbook pages, then the LLM writes an answer using those pages. The model is not trusted to remember government schemes from training.

A hallucination is a confident statement unsupported by the supplied data. For example, a model might invent a “National Farmer Laptop Grant,” promise ₹50,000, and create a fake application URL. That sounds useful but could seriously mislead a citizen.

Our controls reduce this risk:

1. Only five retrieved schemes enter the prompt, so the evidence boundary is small.
2. The model is told not to use outside knowledge or invent names, rules, amounts, or sites.
3. Every mentioned scheme must copy its official URL from context.
4. If nothing fits, the model must refuse instead of selecting the nearest vector result.
5. It says the user **may** fit and asks them to verify, rather than confirming eligibility.
6. The answer follows the query language and script, making Hindi and Hinglish output accessible.
7. A stated state is treated as an eligibility constraint instead of a weak hint.
8. A different-state result must be labelled plainly and cannot be presented as applicable.

RAG reduces hallucination risk but does not mathematically guarantee truth. A model can still misunderstand supplied text, and retrieval can miss the best scheme. Official-link verification remains necessary.

## 4. Why this approach

We did not ask the LLM directly because it could rely on stale training knowledge and invent details without visible evidence. We did not fine-tune because fine-tuning mainly changes behaviour and style; it is expensive to refresh and does not reliably store thousands of changing scheme facts. RAG lets us update the JSON and index without retraining the LLM.

We pass all five results because the frozen evaluation found a correct labelled scheme within five for 84% of queries, compared with 74% within three. The LLM can ignore an irrelevant result, but it cannot use a correct rank-4 or rank-5 scheme if we never provide it.

Groq uses the OpenAI request format. The same Python client sends the same JSON to `https://api.groq.com/openai/v1` instead of OpenAI's server. Gemini also provides a compatible endpoint. The provider, model, and key change; the generation logic does not.

At test time the Groq model was `llama-3.3-70b-versatile`. Groq has announced its shutdown for August 16, 2026, so `GROQ_MODEL` must be changed after that date without changing Python.

## 5. Code walkthrough

The most important function is `answer_query()`:

1. It rejects a blank or non-string query so retrieval never receives meaningless input.
2. `search_schemes(..., top_k=5)` runs the verified Phase 4 retrieval path.
3. `get_llm_settings()` reads the chosen provider, model, endpoint, and secret key.
4. `create_llm_client()` points the shared client at that provider's endpoint.
5. `build_user_prompt()` joins the original query with only the five retrieved records.
6. `chat.completions.create()` sends the strict system rules and grounded user prompt.
7. `OpenAIError` becomes a clear message about internet, key, model, or free-tier limits.
8. An empty provider response becomes an error instead of an empty app answer.
9. The code copies each retrieved ID, name, URL, and score into `schemes_used`.
10. It returns `answer` plus `schemes_used`, so callers can audit exactly what evidence was available.

## 6. How to run and test this phase

From the project root:

```bash
source .venv/bin/activate
python -m backend.app.services.generation "mai kisan hu"
```

If Hugging Face tries an unnecessary metadata check while MiniLM is already cached:

```bash
HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 \
python -m backend.app.services.generation "mai kisan hu"
```

Real test results from July 28, 2026:

**Hinglish farmer query:** `mai kisan hu, do bacche hai, koi scheme batao`

The answer stayed in Roman Hindi and conditionally recommended `Mukhyamantri Bagwani Mission: Kela Vikas Yojana` and `Aam Vikas Yojana`, with both official URLs. It did not address two children because no matching child scheme was retrieved. This is a retrieval limitation, not something generation should invent around.

**English maternity query:** `I am a pregnant woman from a low-income family and need maternity support`

The answer recommended `Janani Shishu Suraksha Karyakram` and `Mukhyamantri Matrupushti Uphar`, included their official URLs, used the context's ₹500 fact, and asked the user to verify eligibility.

**No-match query:** `I want a government scheme to pay for a holiday on Mars`

Raw answer:

```text
No suitable scheme was found in the retrieved results.
```

The refusal passed: it invented no scheme, amount, eligibility rule, or URL.

**State-conflict query:** `मैं राजस्थान का किसान हूं। मेरी उम्र पैंतालीस साल है और बारिश से मेरी फसल खराब हो गई। मुझे crop insurance या financial help की कोई सरकारी scheme बताइए।`

Retrieval missed the correct crop-insurance evidence and returned schemes from Madhya Pradesh, Bihar, and Meghalaya. The tightened prompt said no Rajasthan scheme was found, identified `Krishi Input Anudan Yojana` as Bihar-only, included `https://www.myscheme.gov.in/schemes/kiay`, and refused to imply that it applied in Rajasthan. This does not fix retrieval; it prevents a retrieval miss from becoming a misleading eligibility claim.

## 7. Interview questions

**What is RAG in SchemeSaathi?**  
I first retrieve five relevant schemes from FAISS, then let the LLM explain only those records. It is an open-book answer instead of relying on model memory.

**Why do you retrieve five when Top-3 is your main metric?**  
My measured Top-5 accuracy is 84%, ten points above Top-3. Passing five recovers correct schemes at ranks four and five without changing the embedding model.

**How do you reduce hallucinations?**  
I restrict context, prohibit outside facts, require exact official URLs, ask for conditional eligibility language, and require refusal when no result fits.

**Why not fine-tune the LLM on all schemes?**  
Fine-tuning is not a reliable database and becomes stale when schemes change. With RAG, I can update data and rebuild the index without training a model again.

**Can you guarantee zero hallucinations?**  
No. Prompt grounding reduces risk but cannot guarantee correctness. I return the evidence list and official URLs so every claim can be checked.

## 8. Problems I hit and how I fixed them

(fill this in as you go)
