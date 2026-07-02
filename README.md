# Kindred

An open AI companion for older people who live alone.

Kindred talks with them every day in plain, warm language, remembers their family
and routines, and quietly notices warning signs (going silent for days, confused
speech, a mention of a fall) so it can gently let a trusted family member know.

Built for the Sentient Foundation open-source grant, in answer to their product
request **"A Companion for Aging Well"**.

## Why open

This is the most intimate data a person has: their health, their loneliness, their
family. A closed black box listening to all of that is something no one should put
in front of their parent. Because Kindred is open, a family (or their tech-savvy
grandchild) can see exactly what it does, that data stays private, and communities
can tune it for their own language and culture - versions no vendor would ever fund.

## Designed for a 70-year-old

- **Voice first** - speak a message, Kindred understands it (open Whisper).
- **Photo input** - snap a confusing letter or medicine box, Kindred reads and explains.
- **Almost no typing** - short replies, simple flow, one thing at a time.

## Not a doctor

Kindred is a companion, never a medical device. It does not diagnose or prescribe.
Alerts to family read like "your mum sounds unlike herself today, maybe give her a
call", never a diagnosis.

## Status

MVP in progress. Telegram demo on an open model (via Fireworks). Multilingual by
design - English first, any local language next. See `../applications/01-companion-aging.md`
for the full concept.

## Setup (dev)

```
cp .env.example .env      # fill in tokens and model ids
pip install -r requirements.txt
python -m src.bot
```

## License

Open source (license TBD before public release).