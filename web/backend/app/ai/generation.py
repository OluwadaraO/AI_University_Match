import logging
import re
import time

from app.ai.client import client, MODEL, PROVIDER

logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 4

RETRYABLE_STATUS_CODES = {
    429,
    500,
    502,
    503,
    504,
}


def request_generation(
    prompt: str,
    json_mode: bool = False,
    model: str | None = None,
) -> str:
    selected_model = model or MODEL
    if PROVIDER == "groq":

        options = {
            "model": selected_model,
            "messages": [
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            "temperature": 0,
            "max_completion_tokens": 3000,
        }

        if json_mode:
            options["response_format"] = {
                "type": "json_object"
            }

        response = client.chat.completions.create(
            **options
        )

        choice = response.choices[0]

        if choice.finish_reason == "length":
            raise ValueError(
                "AI response exceeded the completion token limit."
            )

        text = choice.message.content

    elif PROVIDER == "gemini":

        response = client.interactions.create(
            model=selected_model,
            input=prompt,
        )

        text = response.output_text

    else:
        raise ValueError(
            f"Unsupported AI provider: {PROVIDER}"
        )

    if not text or not text.strip():
        raise ValueError(
            "AI provider returned an empty response."
        )

    return text.strip()


def get_retry_delay(
    error: Exception,
    attempt: int,
) -> float:

    delays = []

    response = getattr(error, "response", None)

    if response is not None:
        retry_after = response.headers.get(
            "retry-after"
        )

        if retry_after:
            try:
                delays.append(float(retry_after))
            except ValueError:
                pass

    match = re.search(
        r"try again in\s+([\d.]+)\s*s",
        str(error),
        re.IGNORECASE,
    )

    if match:
        delays.append(float(match.group(1)))

    if delays:
        return max(delays) + 2

    return min(2 ** (attempt + 1), 30)


def generate_text(
    prompt: str,
    json_mode: bool = False,
    model: str | None = None,
) -> str:

    selected_model = model or MODEL

    for attempt in range(MAX_ATTEMPTS):

        try:
            logger.info(
                "Generating response | Provider: %s | Model: %s",
                PROVIDER,
                selected_model,
            )

            return request_generation(
                prompt,
                json_mode=json_mode,
                model=selected_model,
            )

        except Exception as error:

            status_code = getattr(
                error,
                "status_code",
                None,
            )

            if status_code is None:
                status_code = getattr(
                    error,
                    "code",
                    None,
                )

            logger.error(
                "%s request failed | Model: %s | Status: %s | Error: %s",
                PROVIDER,
                selected_model,
                status_code,
                error,
            )

            retryable = str(status_code) in {
                str(code)
                for code in RETRYABLE_STATUS_CODES
            }

            # Retrying cannot resolve a request that
            # individually exceeds the model's token limit.
            error_message = str(error).casefold()

            request_too_large = (
                str(status_code) == "429"
                and "request too large" in error_message
            )

            if (
                not retryable
                or request_too_large
                or attempt == MAX_ATTEMPTS - 1
            ):
                raise

            delay = get_retry_delay(
                error,
                attempt,
            )

            logger.warning(
                "Retrying in %.2f seconds (%s/%s).",
                delay,
                attempt + 1,
                MAX_ATTEMPTS - 1,
            )

            time.sleep(delay)