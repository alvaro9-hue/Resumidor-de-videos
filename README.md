# 🎬 Resumidor de Videos con IA

Extrae transcripciones de **YouTube**, ya sea mediante subtítulos nativos o transcripción por **Whisper** (fallback automático), y genera resúmenes estructurados multinivel vía **OpenRouter** (modelo Nemotron-3 Ultra 550B). Soporta lotes de URLs, paralelismo y agregación multi-video.

---

## 📁 Estructura del proyecto

```
resumidor-videos/
├── .env                      # Claves de API (git-ignored)
├── .env.example              # Plantilla para configurar credenciales
├── main.py                   # 🚀 CLI — punto de entrada
├── requirements.txt          # Dependencias Python
├── AGENTS.md                 # Contexto para asistentes IA (opencode)
│
├── cache/                    # Audio descargado (yt-dlp → mp3)
├── output/                   # 📦 Resúmenes generados (JSON)
│   ├── <video_id>_summary.json   # Por video
│   └── combined_summary.json     # Combinado multi-video
│
└── src/                      # 🧠 Código fuente
    ├── __init__.py
    ├── models.py             # Modelos Pydantic (TranscriptResult, VideoSummary, etc.)
    ├── extractor.py          # Extracción de subtítulos vía youtube-transcript-api
    ├── cleaner.py            # Fallback Whisper + chunking por oraciones
    ├── summarizer.py         # Llamadas a OpenRouter + prompts de sistema
    └── orchestrator.py       # Pipeline: extraer → transcribir → resumir → guardar
```

---

## 🛠️ Stack Tecnológico

| Capa          | Tecnología                                                                 |
|---------------|---------------------------------------------------------------------------|
| Lenguaje      | Python 3.12+                                                              |
| CLI           | `argparse` implícito (sys.argv)                                           |
| Subtítulos    | [`youtube-transcript-api`](https://github.com/jdepoix/youtube-transcript-api) |
| Descarga      | [`yt-dlp`](https://github.com/yt-dlp/yt-dlp) + FFmpeg                     |
| Transcripción | [`openai-whisper`](https://github.com/openai/whisper) modelo `base`       |
| IA / NLP      | [OpenRouter](https://openrouter.ai) (`Nemotron-3 Ultra 550B`, tier gratis) |
| Cliente HTTP  | `openai` Python SDK sobre OpenRouter                                      |
| Validación    | [`pydantic`](https://docs.pydantic.dev/) v2                               |
| Entorno       | [`python-dotenv`](https://github.com/theskumar/python-dotenv)             |
| Detección     | `langdetect`                                                              |
| Concurrencia  | `concurrent.futures.ThreadPoolExecutor`                                   |

---

## ⚙️ Requisitos previos

- **Python 3.12** o superior
- **pip** (incluido con Python)
- **FFmpeg** en el PATH del sistema (necesario para Whisper y yt-dlp)
  - Windows: descargar desde [ffmpeg.org](https://ffmpeg.org/download.html) y agregar `bin/` al PATH
  - Linux: `sudo apt install ffmpeg`
  - macOS: `brew install ffmpeg`
- **Cuenta en [OpenRouter](https://openrouter.ai)** (gratuita, 200 requests/día)

---

## 📦 Instalación y configuración

```bash
# 1. Clonar el repositorio
git clone <repo-url>
cd resumidor-videos

# 2. Crear y activar entorno virtual
python -m venv venv

# Windows
venv\Scripts\activate
# Linux/macOS
source venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Configurar API key
cp .env.example .env
```

Edita `.env` y coloca tu clave de OpenRouter:

```env
OPENROUTER_API_KEY=sk-or-v1-tu_api_key_aqui
```

---

## 🚀 Uso

```bash
# Un solo video
python main.py "https://www.youtube.com/watch?v=VIDEO_ID"

# Varios videos (se procesan en paralelo)
python main.py \
  "https://www.youtube.com/watch?v=ID1" \
  "https://www.youtube.com/watch?v=ID2" \
  "https://youtu.be/ID3"
```

### Flujo de ejecución

```
FASE 1 → Extraer subtítulos (YouTube API)
FASE 2 → Fallback Whisper (si no hay subtítulos)
FASE 3 → Resumir con IA (OpenRouter)
FASE 4 → Guardar resultados JSON
```

### Salida

- `output/<video_id>_summary.json` — resumen individual con bloques temáticos, puntos clave y etiquetas
- `output/combined_summary.json` — si se procesaron varios videos, incluye agregación global

---

## ✨ Características principales

| Feature                          | Detalle                                                                 |
|----------------------------------|-------------------------------------------------------------------------|
| 🎯 **Extracción inteligente**    | Prioriza subtítulos manuales; si no existen, descarga audio y transcribe |
| 🔊 **Transcripción offline**     | Whisper modelo `base` — funciona sin conexión a internet                 |
| 🧩 **Chunking semántico**        | Divide transcripciones largas (~12K chars) en fragmentos por oración     |
| 🤖 **IA multinivel**             | Resume cada fragmento por separado y luego combina en un resumen único   |
| ⚡ **Procesamiento paralelo**    | `ThreadPoolExecutor` con hasta 3 workers simultáneos                    |
| 📊 **Salida estructurada**       | JSON con `summary`, `blocks` (cronológicos), `key_points` y `tags`       |
| 🔗 **Batch multi-video**         | Agrega resultados globales combinando puntos clave y etiquetas           |
| 💸 **Cero costo en API**         | Usa modelo gratuito de OpenRouter (200 requests/día)                    |

---

## 🗺️ Roadmap / Próximos pasos

- [ ] Soporte para más plataformas (Vimeo, Twitch, etc.)
- [ ] Interfaz Web (Streamlit / FastAPI)
- [ ] Exportación a PDF / Markdown
- [ ] Selección de modelo OpenRouter configurable
- [ ] Tests automatizados
- [ ] CI/CD con GitHub Actions
