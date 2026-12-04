#!/usr/bin/env python3
"""
KodGözcü + ElevenLabs TTS - tek dosya
Kullanım:
  export ELEVENLABS_API_KEY=...
  python3 kodgozcu_tts.py "Merhaba dünya"
  # veya dosyadan:
  python3 kodgozcu_tts.py --file review.txt
  # Grok çıktısını seslendir:
  python3 kodgozcu_grok.py app.py | python3 kodgozcu_tts.py --stdin
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("text", nargs="?", help="Seslendirilecek metin")
    ap.add_argument("--file", help="Metin dosyası")
    ap.add_argument("--stdin", action="store_true", help="stdin'den metin oku")
    ap.add_argument("--out", default="kodgozcu_review.mp3", help="Çıkış mp3 dosyası")
    args = ap.parse_args()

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
    elif args.text:
        text = args.text
    else:
        raise SystemExit("Metin ver veya --file / --stdin kullan.")
    text = text.strip()
    if not text:
        print("Boş metin.", file=sys.stderr)
        return 2
    if len(text) > 5000:
        text = text[:5000]
        print("Uyarı: metin 5000 karaktere kırpıldı.", file=sys.stderr)

    try:
        import requests
    except Exception:
        print("requests paketi yok. Kur: pip install requests", file=sys.stderr)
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
        print(f"ElevenLabs hatası: HTTP {r.status_code}: {r.text[:300]}", file=sys.stderr)
        return 1

    out = Path(args.out)
    out.write_bytes(r.content)
    print(f"Ses kaydedildi: {out.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
