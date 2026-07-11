#!/usr/bin/env python3
"""
Generate one MP3 per flashcard using Microsoft Edge neural TTS
(genuine European Portuguese voices, free, no API key).

Usage:
    pip install edge-tts
    python3 tools/generate_audio.py                # female voice (Raquel)
    python3 tools/generate_audio.py pt-PT-DuarteNeural   # male voice

Re-running skips clips that already exist, so it is safe to resume.
Output: www/audio/0001.mp3 ... one file per card, in deck order.
"""
import asyncio
import json
import re
import sys
from pathlib import Path

try:
    import edge_tts
except ImportError:
    sys.exit("Missing dependency. Run:  pip install edge-tts")

VOICE = sys.argv[1] if len(sys.argv) > 1 else "pt-PT-RaquelNeural"
ROOT = Path(__file__).resolve().parent.parent
DECK_JS = ROOT / "www" / "deck.js"
OUT = ROOT / "www" / "audio"


def load_deck():
    text = DECK_JS.read_text(encoding="utf-8")
    payload = text[text.index("=") + 1 :].strip().rstrip(";")
    return json.loads(payload)


def clean(pt: str) -> str:
    # "obrigado / obrigada" -> both variants with a pause; strip ellipses
    return re.sub(r"\s*/\s*", ", ", pt).replace("\u2026", "").strip()


async def main():
    deck = load_deck()
    OUT.mkdir(exist_ok=True)
    done = skipped = failed = 0
    for i, entry in enumerate(deck):
        pt = entry[0]
        f = OUT / f"{i + 1:04d}.mp3"
        if f.exists() and f.stat().st_size > 0:
            skipped += 1
            continue
        try:
            await edge_tts.Communicate(clean(pt), VOICE, rate="-15%").save(str(f))
            done += 1
            print(f"[{i + 1}/{len(deck)}] {pt}")
        except Exception as e:
            failed += 1
            print(f"[{i + 1}/{len(deck)}] FAILED {pt}: {e}")
    total_mb = sum(p.stat().st_size for p in OUT.glob("*.mp3")) / 1e6
    print(f"\nGenerated {done}, skipped {skipped} existing, failed {failed}.")
    print(f"Total audio size: {total_mb:.1f} MB in {OUT}")
    if failed:
        print("Re-run the script to retry failed clips.")


if __name__ == "__main__":
    asyncio.run(main())
