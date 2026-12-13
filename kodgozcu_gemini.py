#!/usr/bin/env python3
"""
KodGözcü (Google Gemini, OpenAI-uyumlu) - tek dosya
Kullanım:
  export GEMINI_API_KEY=...
  python3 kodgozcu_gemini.py path/to/file.py
  # veya stdin:
  git diff | python3 kodgozcu_gemini.py --diff
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path


SYSTEM = (
    "Sen kıdemli bir yazılım mühendisi ve güvenlik incelemecisin. "
    "Sadece verilen kod/diff'i değerlendir. Türkçe, kısa ve net yaz. "
    "Çıktı formatı: madde madde (🐛 bug, 🔒 güvenlik, ⚡ performans, 📝 kalite). "
    "Ciddi sorun yoksa 'LGTM ✅' yaz."
)


def read_input(path: str | None, use_diff: bool) -> str:
    if use_diff:
        return sys.stdin.read()
    if not path:
        raise SystemExit("Dosya yolu ver veya --diff ile stdin kullan.")
    p = Path(path)
    if not p.exists():
        raise SystemExit(f"Dosya yok: {p}")
    return p.read_text(encoding="utf-8", errors="replace")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("file", nargs="?", help="İncelenecek dosya")
    ap.add_argument("--diff", action="store_true", help="stdin'den diff oku")
    args = ap.parse_args()

    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("HATA: GEMINI_API_KEY yok. .env yükle veya export et.", file=sys.stderr)
        return 2

    base_url = os.getenv(
        "GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/"
    ).rstrip("/")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    content = read_input(args.file, args.diff).strip()
    if not content:
        print("Boş girdi.", file=sys.stderr)
        return 2
    # çok uzunsa kırp
    content = content[:120000]

    try:
        from openai import OpenAI
    except Exception:
        print("openai paketi yok. Kur: pip install openai", file=sys.stderr)
        return 2

    client = OpenAI(api_key=api_key, base_url=base_url)
    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"Kod/diff:\n\n```\n{content}\n```"},
        ],
        temperature=0.2,
    )
    print((resp.choices[0].message.content or "").strip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
