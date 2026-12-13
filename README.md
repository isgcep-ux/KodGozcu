# KodGozcu

Kod inceleme yardımcıları (Türkçe). Verilen dosyayı veya `git diff` çıktısını inceleyip bug / güvenlik / performans / kalite notları çıkarır.

## Seçenekler

| Script | Sağlayıcı | Gereken |
|---|---|---|
| `kodgozcu_ollama.py` | Ollama (yerel, ücretsiz) | Ollama kurulu + model |
| `kodgozcu_claude.py` | Anthropic Claude | `ANTHROPIC_API_KEY` |
| `kodgozcu_grok.py` | xAI Grok (OpenAI uyumlu) | `XAI_API_KEY` |
| `kodgozcu_gemini.py` | Google Gemini (OpenAI uyumlu) | `GEMINI_API_KEY` |
| `kodgozcu_tts.py` | ElevenLabs TTS | `ELEVENLABS_API_KEY` |

## Ollama (önerilen / yerel)

1. [Ollama](https://ollama.com) kurun (Windows: https://ollama.com/download/windows, token gerekmez).
2. Model indirin (hafif, kasma yapmaz):
   ```bash
   ollama pull qwen2.5-coder:1.5b
   ```
3. Çalıştırın:
   ```bash
   python kodgozcu_ollama.py path/to/file.py
   git diff | python kodgozcu_ollama.py --diff
   ```

Ortam değişkenleri (opsiyonel):
- `OLLAMA_HOST` (varsayılan: `http://localhost:11434`)
- `OLLAMA_MODEL` (varsayılan: `qwen2.5-coder:1.5b`; daha güçlü ama ağır: `qwen2.5-coder:3b` / `7b`)

## VS Code

Repo içinde `.vscode/tasks.json` hazır.

- `Ctrl+Shift+P` → **Tasks: Run Task**
  - **KodGozcu (Ollama): Aktif dosyayı incele** (açık dosyayı inceler)
  - **KodGozcu (Ollama): Git diff incele**
  - **KodGozcu (Ollama): Staged diff incele**

> Önce Ollama’nın çalıştığından emin olun (`ollama serve` / masaüstü uygulaması).

## Diğer sağlayıcılar

```bash
# Claude
export ANTHROPIC_API_KEY=...
python kodgozcu_claude.py app.py

# Grok (xAI)
export XAI_API_KEY=...
python kodgozcu_grok.py app.py

# Gemini (Google)
export GEMINI_API_KEY=...
python kodgozcu_gemini.py app.py
```

Hepsi tek girişten de çağrılabilir:

```bash
python KodGozcu_all.py review-grok app.py
python KodGozcu_all.py review-gemini app.py
python KodGozcu_all.py review-claude --diff < diff.txt
```

## GUI (app.py)

`python app.py` ile açılır. Üstteki **Sağlayıcı** menüsünden **Groq** veya **Gemini** seçin; model
listesi ve anahtar alanı (`GROQ_API_KEY` / `GEMINI_API_KEY`) buna göre güncellenir.

## Web / deneysel

- `server.py` + `index.html` / `app.js`: basit web arayüzü.
- `qwen4-webgpu/`: tarayıcıda WebGPU ile Qwen4 deneyi (bkz. `qwen4-webgpu/README.md`).
