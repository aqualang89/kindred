from pathlib import Path
from . import llm, memory

PROMPTS = Path(__file__).resolve().parent.parent / "prompts"


def _p(name):
    return (PROMPTS / name).read_text(encoding="utf-8")


SYSTEM = _p("system.md")


def reply(chat_id, text, image_url=None):
    memory.ensure_user(chat_id)
    memory.seen(chat_id)

    msgs = _vision_msgs(chat_id, text, image_url) if image_url else _text_msgs(chat_id, text)
    answer = llm.chat(msgs)

    memory.log(chat_id, "user", text or "[photo]")
    memory.log(chat_id, "assistant", answer)

    concern = None
    if text:
        _remember(chat_id, text)
        concern = _check_risk(text)
    return answer, concern


def _memory_blocks(chat_id):
    blocks = []
    core = memory.anchors(chat_id)
    if core:
        blocks.append("Core things about them - always keep these in mind:\n- " + "\n- ".join(core))
    fx = memory.facts(chat_id)
    if fx:
        blocks.append("Other things you remember:\n- " + "\n- ".join(fx))
    return blocks


def _text_msgs(chat_id, text):
    msgs = [{"role": "system", "content": SYSTEM}]
    for b in _memory_blocks(chat_id):
        msgs.append({"role": "system", "content": b})
    msgs += memory.history(chat_id)
    msgs.append({"role": "user", "content": text})
    return msgs


def _vision_msgs(chat_id, text, image_url):
    # Qwen vision on Fireworks 500s when several messages precede the image,
    # so fold everything into a single system message.
    parts = [SYSTEM] + _memory_blocks(chat_id)
    recent = memory.history(chat_id, limit=6)
    if recent:
        lines = [f"{m['role']}: {m['content']}" for m in recent]
        parts.append("Recent conversation:\n" + "\n".join(lines))
    return [
        {"role": "system", "content": "\n\n".join(parts)},
        {"role": "user", "content": [
            {"type": "text", "text": text or "Look at this and tell me plainly what it is."},
            {"type": "image_url", "image_url": {"url": image_url}},
        ]},
    ]


def morning(chat_id):
    fx = memory.facts(chat_id)
    bits = memory.anchors(chat_id) + fx
    remembered = ("Things you remember: " + "; ".join(bits)) if bits else ""
    msgs = [
        {"role": "system", "content": SYSTEM},
        {"role": "system", "content":
            "Write one short, warm good-morning message to them. "
            "Mention something you remember if it fits naturally. One or two sentences. " + remembered},
    ]
    return llm.chat(msgs, max_tokens=120)


def _remember(chat_id, text):
    out = llm.chat(
        [{"role": "system", "content": _p("extract_facts.md")},
         {"role": "user", "content": text}],
        max_tokens=200,
    )
    for line in out.splitlines():
        fact = line.strip("-* ").strip()
        if not fact or fact.lower() == "none":
            continue
        anchor = 0
        if fact.lower().startswith("[core]"):
            anchor = 1
            fact = fact[len("[core]"):].strip()
        memory.add_fact(chat_id, fact, anchor)


def pin(chat_id, text):
    memory.add_fact(chat_id, text, anchor=1)


def _check_risk(text):
    out = llm.chat(
        [{"role": "system", "content": _p("risk_check.md")},
         {"role": "user", "content": text}],
        max_tokens=60,
    ).strip()
    if out and not out.upper().startswith("SAFE"):
        return out
    return None