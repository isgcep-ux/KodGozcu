#!/usr/bin/env python3
"""
KodGözcü (Anthropic Claude) - tek dosya
Kullanım:
  export ANTHROPIC_API_KEY=...
  python3 kodgozcu_claude.py path/to/file.py
  git diff | python3 kodgozcu_claude.py --diff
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

    api_key = os.getenv("ANTHROPIC_API_KEY", "").strip()
    if not api_key:
        print("HATA: ANTHROPIC_API_KEY yok.", file=sys.stderr)
        return 2

    model = os.getenv("ANTHROPIC_MODEL", "claude-3-5-sonnet-latest")
    content = read_input(args.file, args.diff).strip()
    if not content:
        print("Boş girdi.", file=sys.stderr)
        return 2
    content = content[:120000]

    try:
        import anthropic
    except Exception:
        print("anthropic paketi yok. Kur: pip install anthropic", file=sys.stderr)
        return 2

    client = anthropic.Anthropic(api_key=api_key)
    msg = client.messages.create(
        model=model,
        max_tokens=1600,
        system=SYSTEM,
        messages=[{"role": "user", "content": f"Kod/diff:\n\n```\n{content}\n```"}],
    )
    text = ""
    for block in msg.content:
        if getattr(block, "type", None) == "text":
            text += block.text
    print(text.strip() or "(boş yanıt)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
