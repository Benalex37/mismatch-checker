import os

from dotenv import load_dotenv
from google import genai

load_dotenv()

# Try the first model. If it is busy or out of free requests, try the next one.
MODELS = ["gemini-3.6-flash", "gemini-3.5-flash", "gemini-2.5-flash", "gemini-3.1-flash-lite"]


def ask_gemini(prompt, config=None):
    client = genai.Client(
        api_key=os.getenv("GEMINI_API_KEY"), http_options={"timeout": 30000}
    )
    for model in MODELS:
        try:
            return client.models.generate_content(model=model, contents=prompt, config=config)
        except genai.errors.ServerError:
            continue  # server busy: try the next model
        except genai.errors.ClientError as e:
            if e.code == 429:
                continue  # free daily limit used up for this model: try the next one
            raise
    raise RuntimeError(
        "Gemini is busy or the free daily limit is used up. Please try again later."
    )
