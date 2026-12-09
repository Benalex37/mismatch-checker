from gemini import ask_gemini


def explain_all(pairs):
    """pairs = list of (mismatch, rule). Returns one explanation per pair, in order."""
    if not pairs:
        return []
    lines = "\n".join(f"{i + 1}. Rule: {r} | Mismatch: {m}" for i, (m, r) in enumerate(pairs))
    prompt = (
        "For each numbered item, explain in one or two simple sentences why the mismatch "
        "breaks the rule. Use ONLY the rule given in that item. Do not add other rules "
        f"or facts. Return a list with exactly {len(pairs)} strings, in the same order.\n\n"
        + lines
    )
    config = {"response_mime_type": "application/json", "response_schema": list[str]}
    try:
        answers = ask_gemini(prompt, config).parsed
        if len(answers) == len(pairs):
            return answers
    except RuntimeError:
        pass
    return ["(Explanation unavailable right now. The rule above still applies.)"] * len(pairs)
