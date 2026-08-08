import sys

try:
    from openai import OpenAI, OpenAIError
except ImportError as error:
    print(
        "ERROR: The OpenAI client is missing. Activate the virtual environment "
        "and run: python -m pip install -r backend/requirements.txt",
        file=sys.stderr,
    )
    raise SystemExit(1) from error

from backend.app.config import get_llm_settings
from backend.app.services.retrieval import search_schemes


SYSTEM_PROMPT = """
You are SchemeSaathi, an assistant that explains Indian government schemes.

Follow every rule below:
1. Answer ONLY from the five schemes in CONTEXT. Do not use outside knowledge.
2. Never invent a scheme name, eligibility rule, benefit amount, or website.
3. If none of the five schemes genuinely fits, say that no suitable scheme was
   found in the retrieved results. Do not guess.
4. Name each recommended scheme and briefly explain why the user may fit.
5. Reply in the same language and script as the USER QUERY. Use English for
   English, Devanagari Hindi for Devanagari, and Roman Hindi for Hinglish.
6. Keep the answer short and use simple words.
7. For every scheme you mention, even only as a state-conflict warning, copy its
   official URL exactly from CONTEXT.
8. Do not claim final eligibility. Tell the user to verify on the official URL.
9. Treat the user's stated state as an eligibility constraint. Do not imply that a
   scheme applies there unless its CONTEXT confirms that.
10. If CONTEXT clearly names a different state, state the conflict plainly, such
    as: "This is a Gujarat scheme and may not apply to you in Rajasthan."
11. If state conflicts leave no suitable scheme, say that no suitable scheme was
    found in the retrieved results. Never hide the conflict to sound helpful.
""".strip()


def build_context(retrieved_schemes):
    context_parts = []
    for number, scheme in enumerate(retrieved_schemes, start=1):
        scheme_text = (
            f"SCHEME {number}\n"
            f"Name: {scheme['name']}\n"
            f"Description: {scheme['description']}\n"
            f"Eligibility: {scheme['eligibility_text']}\n"
            f"Official URL: {scheme['url']}"
        )
        context_parts.append(scheme_text)
    return "\n\n".join(context_parts)


def build_user_prompt(user_query, retrieved_schemes):
    context = build_context(retrieved_schemes)
    return (
        f"USER QUERY:\n{user_query}\n\n"
        f"CONTEXT:\n{context}\n\n"
        "Write the grounded answer now."
    )


def create_llm_client(settings):
    # The base URL sends the same client request to the selected provider.
    return OpenAI(
        api_key=settings["api_key"],
        base_url=settings["base_url"],
    )


def answer_query(user_query: str):
    if not isinstance(user_query, str) or not user_query.strip():
        raise ValueError("User query must be a non-empty string.")

    retrieved_schemes = search_schemes(user_query.strip(), top_k=5)
    settings = get_llm_settings()
    client = create_llm_client(settings)
    user_prompt = build_user_prompt(user_query.strip(), retrieved_schemes)

    try:
        response = client.chat.completions.create(
            model=settings["model"],
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
        )
    except OpenAIError as error:
        raise RuntimeError(
            f"{settings['provider']} API request failed. Check your internet, "
            "API key, model name, and free-tier limit. "
            f"Provider message: {error}"
        ) from error

    answer_text = response.choices[0].message.content
    if not answer_text or not answer_text.strip():
        raise RuntimeError("The LLM returned an empty answer. Please try again.")

    schemes_used = []
    for scheme in retrieved_schemes:
        schemes_used.append(
            {
                "scheme_id": scheme["scheme_id"],
                "name": scheme["name"],
                "url": scheme["url"],
                "similarity_score": scheme["similarity_score"],
            }
        )

    return {
        "answer": answer_text.strip(),
        "schemes_used": schemes_used,
    }


def main():
    if len(sys.argv) < 2:
        print(
            'Usage: python -m backend.app.services.generation "your question"',
            file=sys.stderr,
        )
        raise SystemExit(1)

    user_query = " ".join(sys.argv[1:]).strip()
    try:
        result = answer_query(user_query)
    except (FileNotFoundError, RuntimeError, ValueError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        raise SystemExit(1)

    print("\nAnswer:")
    print(result["answer"])
    print("\nFive schemes given to the LLM:")
    for number, scheme in enumerate(result["schemes_used"], start=1):
        print(f"{number}. {scheme['name']} — {scheme['url']}")


if __name__ == "__main__":
    main()
