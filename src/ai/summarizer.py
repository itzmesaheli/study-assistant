"""AI module: summarizes note chunks using the Google Gemini API."""
import http.client
import json
import time
import urllib.error
import urllib.request

API_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

PROMPT = (
    "Summarize these study notes for a student in at most 5 short bullet points. "
    "Use only information from the notes.\n\nNOTES:\n{text}"
)


class SummaryError(Exception):
    """Raised when a summary cannot be created."""


def ask_ai(prompt, api_key, model):
    """Send one prompt to the AI service and return its reply text."""
    body = json.dumps({"contents": [{"parts": [{"text": prompt}]}]}).encode("utf-8")
    request = urllib.request.Request(
        API_URL.format(model=model),
        data=body,
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
    )

    data = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                data = json.load(response)
            break
        except urllib.error.HTTPError as error:
            hints = {
                400: "Check that the API key is correct.",
                403: "The API key is not allowed to use this service.",
                404: "The model name was not found.",
                429: "Usage limit reached. Wait and try again.",
                503: "The service is busy. Try again later.",
            }
            if error.code in (429, 500, 503) and attempt < 2:
                time.sleep(5 * (attempt + 1))  # wait, then try again
                continue
            hint = hints.get(error.code, "Try again later.")
            raise SummaryError(f"AI service error {error.code}. {hint}")
        except (OSError, http.client.HTTPException) as error:
            if attempt < 2:
                time.sleep(3)
                continue
            raise SummaryError(
                f"Could not reach the AI service ({type(error).__name__}: {error})."
            )
        except ValueError:
            raise SummaryError("The AI service sent an unreadable reply.")

    try:
        parts = data["candidates"][0]["content"]["parts"]
        reply = "".join(part.get("text", "") for part in parts).strip()
    except (KeyError, IndexError, TypeError, AttributeError):
        reply = ""
    if not reply:
        raise SummaryError("The AI service returned no summary.")
    return reply


def summarize(chunks, api_key, model):
    """Summarize each chunk, then combine them if there is more than one."""
    if not chunks:
        raise SummaryError("There is no text to summarize.")
    if not api_key:
        raise SummaryError("API key missing. Add AI_API_KEY to your .env file.")

    summaries = [ask_ai(PROMPT.format(text=chunk), api_key, model) for chunk in chunks]
    if len(summaries) == 1:
        return summaries[0]
    return ask_ai(PROMPT.format(text="\n".join(summaries)), api_key, model)
