#!/usr/bin/env python3
"""
KodGözcü (Ollama - yerel model) - tek dosya
Kullanım:
  ollama pull qwen2.5-coder:1.5b
  python3 kodgozcu_ollama.py path/to/file.py
  git diff | python3 kodgozcu_ollama.py --diff

Ortam değişkenleri:
  OLLAMA_HOST  (varsayılan: http://localhost:11434)
  OLLAMA_MODEL (varsayılan: qwen2.5-coder:1.5b)
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

# Windows konsolunda emoji/unicode yazdırma hatasını önle
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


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

    host = os.getenv("OLLAMA_HOST", "http://localhost:11434").rstrip("/")
    model = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:1.5b")

    content = read_input(args.file, args.diff).strip()
    if not content:
        print("Boş girdi.", file=sys.stderr)
        return 2
    content = content[:120000]

    payload = {
        "model": model,
        "stream": False,
        "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": f"Kod/diff:\n\n```\n{content}\n```"},
        ],
        "options": {"temperature": 0.2},
    }

    req = urllib.request.Request(
        f"{host}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.URLError as e:
        print(f"HATA: Ollama'ya bağlanılamadı ({host}). Ollama çalışıyor mu?", file=sys.stderr)
        print(f"Detay: {e}", file=sys.stderr)
        return 2
    except Exception as e:
        print(f"HATA: {e}", file=sys.stderr)
        return 2

    message = (data.get("message") or {}).get("content", "").strip()
    if not message:
        # bazı sürümlerde hata mesajı dönebilir
        err = data.get("error")
        if err:
            print(f"HATA: {err}", file=sys.stderr)
            return 2
        print("(boş yanıt)")
        return 1

    print(message)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
