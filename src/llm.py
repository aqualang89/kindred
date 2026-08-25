import re
import time
import httpx
from openai import OpenAI
from . import config, usage

# trust_env=False so we don't inherit a system proxy that 407s on every call
client = OpenAI(
    api_key=config.FW_KEY,
    base_url=config.FW_BASE,
    http_client=httpx.Client(trust_env=False, timeout=60),
)

# speech-to-text runs on Groq (Fireworks dropped audio); Groq needs the proxy
groq = OpenAI(
    api_key=config.GROQ_KEY,
    base_url=config.GROQ_BASE,
    http_client=httpx.Client(proxy=config.PROXY, timeout=60),
)


def chat(messages, model=None, max_tokens=600):
    m = model or config.CHAT_MODEL
    t0 = time.monotonic()
    r = client.chat.completions.create(
        model=m,
        messages=messages,
        max_tokens=max_tokens,
        reasoning_effort="none",  # qwen is a reasoning model; keep it from thinking out loud
    )
    text = _clean(r.choices[0].message.content)
    usage.log(m, r.usage, int((time.monotonic() - t0) * 1000), wasted=not text)
    return text


def transcribe(audio_bytes, filename="voice.ogg"):
    r = groq.audio.transcriptions.create(
        model=config.STT_MODEL,
        file=(filename, audio_bytes, "audio/ogg"),
    )
    return r.text


# reasoning models (qwen) tend to leak their chain of thought; strip it
def _clean(text):
    if not text:
        return ""
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.S)
    return text.strip()