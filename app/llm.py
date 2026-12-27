"""One function to call any OpenAI-compatible LLM, with rate limiting and retries."""
import os
import time

from openai import APIConnectionError, APIStatusError, OpenAI

_last_call = 0.0


def _wait_for_slot():
    global _last_call
    gap = 60 / max(float(os.getenv("REQUESTS_PER_MINUTE", "10")), 0.1)
    time.sleep(max(0.0, _last_call + gap - time.monotonic()))
    _last_call = time.monotonic()


def chat(model: str, system: str, user: str, retries: int = 4) -> dict:
    """Return the text, token counts and the latency of the successful attempt."""
    client = OpenAI(
        api_key=os.environ["LLM_API_KEY"],
        base_url=os.getenv("LLM_BASE_URL"),
        max_retries=0,  # we retry ourselves so waiting time is not counted as latency
        timeout=60,
    )
    for attempt in range(retries + 1):
        _wait_for_slot()
        try:
            start = time.perf_counter()
            reply = client.chat.completions.create(
                model=model,
                messages=[{"role": "system", "content": system},
                          {"role": "user", "content": user}],
            )
            latency = time.perf_counter() - start
            break
        except (APIConnectionError, APIStatusError) as error:
            status = getattr(error, "status_code", None)
            temporary = status is None or status == 429 or status >= 500
            if attempt == retries or not temporary:
                raise
            time.sleep(10 * (attempt + 1))

    usage = reply.usage
    input_tokens = usage.prompt_tokens if usage else 0
    output_tokens = 0
    if usage:
        # total - prompt also counts "thinking" tokens, which are billed as output
        output_tokens = max(usage.completion_tokens or 0,
                            (usage.total_tokens or 0) - input_tokens)
    return {"text": reply.choices[0].message.content or "", "latency": latency,
            "input_tokens": input_tokens, "output_tokens": output_tokens}
