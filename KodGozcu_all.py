#!/usr/bin/env python3
"""
KodGözcü All-in-One (CLI)
Alt komutlar:
  review-grok   : xAI Grok (OpenAI-uyumlu) ile dosya/diff incele
  review-gemini : Google Gemini (OpenAI-uyumlu) ile dosya/diff incele
  review-claude : Anthropic Claude ile dosya/diff incele
  tts           : ElevenLabs TTS (metin -> mp3)

Örnek:
  python3 KodGozcu_all.py review-grok app.py
  git diff | python3 KodGozcu_all.py review-grok --diff
  python3 KodGozcu_all.py review-gemini app.py
  git diff | python3 KodGozcu_all.py review-gemini --diff
  python3 KodGozcu_all.py review-claude --diff < diff.txt
  python3 KodGozcu_all.py tts "Merhaba" --out out.mp3
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path


SYSTEM_REVIEW = (
    "Sen kıdemli bir yazılım mühendisi ve güvenlik incelemecisin. "
    "Sadece verilen kod/diff'i değerlendir. Türkçe, kısa ve net yaz. "
    "Çıktı formatı: madde madde (🐛 bug, 🔒 güvenlik, ⚡ performans, 📝 kalite). "
    "Ciddi sorun yoksa 'LGTM ✅' yaz."
)


def read_input(path: str | None, use_diff: bool) -> str:
    if use_diff:
        return sys.stdin.read()
    if not path:
        raise SystemExit("Dosya yolu ver veya --diff kullan (stdin).")
    p = Path(path)
    if not p.exists():
        raise SystemExit(f"Dosya yok: {p}")
    return p.read_text(encoding="utf-8", errors="replace")


def cmd_review_grok(args: argparse.Namespace) -> int:
    api_key = os.getenv("XAI_API_KEY", "").strip()
    if not api_key:
        print("HATA: XAI_API_KEY yok.", file=sys.stderr)
        return 2
    base_url = os.getenv("XAI_BASE_URL", "https://api.x.ai/v1").rstrip("/")
    model = os.getenv("XAI_MODEL", "grok-2-latest")
    content = read_input(args.file, args.diff).strip()[:120000]
    if not content:
        print("Boş girdi.", file=sys.stderr)
        return 2
    try:
        from openai import OpenAI
    except Exception:
        print("Kur: pip install openai", file=sys.stderr)
        return 2
    client = OpenAI(api_key=api_key, base_url=base_url)
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_REVIEW},
            {"role": "user", "content": f"Kod/diff:\n\n```\n{content}\n```"},
        ],
        temperature=0.2,
    )
    print((resp.choices[0].message.content or "").strip())
    return 0


def cmd_review_claude(args: argparse.Namespace) -> int:
    api_key = os.getenv("ANTHROPIC_API_KEY", "").strip()
    if not api_key:
        print("HATA: ANTHROPIC_API_KEY yok.", file=sys.stderr)
        return 2
    model = os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-latest")
    content = read_input(args.file, args.diff).strip()[:120000]
    if not content:
        print("Boş girdi.", file=sys.stderr)
        return 2
    try:
        import anthropic
    except Exception:
        print("Kur: pip install anthropic", file=sys.stderr)
        return 2
    client = anthropic.Anthropic(api_key=api_key)
    msg = client.messages.create(
        model=model,
        max_tokens=1600,
        system=SYSTEM_REVIEW,
        messages=[{"role": "user", "content": f"Kod/diff:\n\n```\n{content}\n```"}],
    )
    out = ""
    for b in msg.content:
        if getattr(b, "type", None) == "text":
            out += b.text
    print(out.strip() or "(boş yanıt)")
    return 0


def cmd_review_gemini(args: argparse.Namespace) -> int:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("HATA: GEMINI_API_KEY yok.", file=sys.stderr)
        return 2
    base_url = os.getenv(
        "GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/"
    ).rstrip("/")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    content = read_input(args.file, args.diff).strip()[:120000]
    if not content:
        print("Boş girdi.", file=sys.stderr)
        return 2
    try:
        from openai import OpenAI
    except Exception:
        print("Kur: pip install openai", file=sys.stderr)
        return 2
    client = OpenAI(api_key=api_key, base_url=base_url)
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_REVIEW},
            {"role": "user", "content": f"Kod/diff:\n\n```\n{content}\n```"},
        ],
        temperature=0.2,
    )
    print((resp.choices[0].message.content or "").strip())
    return 0


def cmd_tts(args: argparse.Namespace) -> int:
    api_key = os.getenv("ELEVENLABS_API_KEY", "").strip()
    if not api_key:
        print("HATA: ELEVENLABS_API_KEY yok.", file=sys.stderr)
        return 2
    voice = os.getenv("ELEVENLABS_VOICE_ID", "21m00Tcm4TlvDq8ikWAM").strip()
    model = os.getenv("ELEVENLABS_MODEL_ID", "eleven_multilingual_v2").strip()
    if args.stdin:
        text = sys.stdin.read()
    elif args.file:
        p = Path(args.file)
        if not p.exists():
            raise SystemExit(f"Dosya yok: {p}")
        text = p.read_text(encoding="utf-8", errors="replace")
    else:
        text = args.text or ""
    text = text.strip()[:5000]
    if not text:
        print("Boş metin.", file=sys.stderr)
        return 2
    try:
        import requests
    except Exception:
        print("Kur: pip install requests", file=sys.stderr)
        return 2
    r = requests.post(
        f"https://api.elevenlabs.io/v1/text-to-speech/{voice}",
        headers={
            "xi-api-key": api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg",
        },
        json={
            "text": text,
            "model_id": model,
            "voice_settings": {"stability": 0.4, "similarity_boost": 0.8},
        },
        timeout=120,
    )
    if r.status_code != 200:
        print(f"ElevenLabs HTTP {r.status_code}: {r.text[:300]}", file=sys.stderr)
        return 1
    Path(args.out).write_bytes(r.content)
    print(f"Kaydedildi: {Path(args.out).resolve()}")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(prog="KodGozcu_all.py")
    sub = ap.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("review-grok", help="xAI Grok ile incele")
    g.add_argument("file", nargs="?")
    g.add_argument("--diff", action="store_true")
    g.set_defaults(func=cmd_review_grok)

    gm = sub.add_parser("review-gemini", help="Google Gemini ile incele")
    gm.add_argument("file", nargs="?")
    gm.add_argument("--diff", action="store_true")
    gm.set_defaults(func=cmd_review_gemini)

    c = sub.add_parser("review-claude", help="Anthropic Claude ile incele")
    c.add_argument("file", nargs="?")
    c.add_argument("--diff", action="store_true")
    c.set_defaults(func=cmd_review_claude)

    t = sub.add_parser("tts", help="ElevenLabs TTS")
    t.add_argument("text", nargs="?")
    t.add_argument("--file")
    t.add_argument("--stdin", action="store_true")
    t.add_argument("--out", default="kodgozcu_review.mp3")
    t.set_defaults(func=cmd_tts)

    args = ap.parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
