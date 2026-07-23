# 🎬 Resumidor de Videos con IA

> Extrae transcripciones de YouTube y genera resúmenes estructurados multinivel mediante inteligencia artificial.

[![Build Status](https://img.shields.io/badge/build-pending-lightgrey)]()
[![License](https://img.shields.io/badge/license-MIT-blue)]()
[![Version](https://img.shields.io/badge/version-0.1.0-blue)]()
[![Python Version](https://img.shields.io/badge/python-3.12%2B-blue)]()
[![Node Version](https://img.shields.io/badge/node-18%2B-green)]()
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115%2B-009688)]()
[![React](https://img.shields.io/badge/React-19-61DAFB)]()
[![OpenRouter](https://img.shields.io/badge/OpenRouter-Nemotron%20550B%20Free-FF6F00)]()

---

## Descripción General

Resumidor de Videos es una herramienta full-stack que automatiza el resumen de contenido audiovisual de YouTube. El sistema extrae transcripciones —priorizando subtítulos manuales, con fallback automático a transcripción por Whisper—, las fragmenta en chunks semánticos y las envía a un modelo de lenguaje de última generación (Nemotron-3 Ultra 550B vía OpenRouter) para generar resúmenes estructurados con bloques temáticos, puntos clave y etiquetas.

**¿Por qué esta herramienta?**

- Ahorra horas de visionado: en segundos obtienes la esencia de cualquier video.
- Ideal para investigadores, creadores de contenido, estudiantes y profesionales que necesitan procesar grandes volúmenes de video tutorial, gameplays, conferencias o documentación técnica en video.
- Soporta lotes de URLs con procesamiento paralelo y agregación multi-video.
- Ofrece dos interfaces: CLI para scripting/automatización y web app para uso interactivo.

![Demo](demo.png)

---

## Características Principales

- **Extracción inteligente de subtítulos** — Prioriza subtítulos manuales sobre automáticos; si no existen, descarga el audio vía `yt-dlp` y transcribe con Whisper modelo `base`.
- **Chunking semántico** — Divide transcripciones largas en fragmentos de ~12 000 caracteres respetando límites de oración, optimizando el contexto para la IA.
- **Resumen multinivel** — Cada fragmento se resume por separado y luego se combina en un único resumen coherente y estructurado.
- **Procesamiento paralelo** — `ThreadPoolExecutor` con hasta 3 workers simultáneos para procesar lotes de videos de forma eficiente.
- **Salida estructurada en JSON** — Resúmenes con bloques cronológicos, puntos clave, etiquetas y metadatos del video (`video_id`, título, idioma, fuente).
- **Agregación multi-video** — Al procesar varios videos, genera un resumen combinado con puntos clave y etiquetas globales deduplicadas.
- **Web app interactiva** — Interfaz moderna con React + MUI que permite enviar URLs, ver progreso en tiempo real y explorar resultados.
- **CLI para automatización** — Scripteable, ideal para pipelines CI/CD o procesamiento por lotes desde terminal.
- **Cero costo en API** — Utiliza el tier gratuito de OpenRouter (200 requests/día) con el modelo Nemotron-3 Ultra 550B.

---

## Arquitectura y Stack Tecnológico

| Capa | Tecnología | Propósito |
|---|---|---|
| **Lenguaje** | Python 3.12+ | Lógica principal del pipeline. |
| **CLI** | `argparse` nativo / `sys.argv` | Punto de entrada por terminal. |
| **Backend API** | FastAPI + Uvicorn | Servidor REST para la web app. |
| **Frontend** | React 19 + MUI 9 | Interfaz de usuario interactiva. |
| **Build Frontend** | Vite 8 + TypeScript 6 + oxlint | Bundling, type-checking y linting modernos. |
| **Subtítulos** | `youtube-transcript-api` 1.2.4 | Obtención de subtítulos nativos de YouTube. |
| **Descarga de audio** | `yt-dlp` + FFmpeg | Descarga y conversión a MP3 para Whisper. |
| **Transcripción** | `openai-whisper` (modelo `base`) | Transcripción offline de audio a texto. |
| **IA generativa** | OpenRouter (`Nemotron-3 Ultra 550B`) | Resumen y combinación de fragmentos. |
| **Cliente HTTP** | `openai` Python SDK | Comunicación con la API de OpenRouter. |
| **Validación** | Pydantic v2 | Modelos de datos tipados y validación. |
| **Entorno** | `python-dotenv` | Carga de variables de entorno desde `.env`. |
| **Detección de idioma** | `langdetect` | Identificación del idioma de la transcripción. |
| **Concurrencia** | `concurrent.futures` | `ThreadPoolExecutor` para paralelismo. |

---

## Estructura del Repositorio

```
resumidor-videos/
├── .env                          # Claves de API (git-ignored)
├── .env.example                  # Plantilla para variables de entorno
├── main.py                       # CLI — punto de entrada por terminal
├── requirements.txt              # Dependencias Python
├── AGENTS.md                     # Contexto para asistentes IA (OpenCode)
│
├── src/                          # Pipeline de procesamiento
│   ├── models.py                 # Modelos Pydantic (SubtitleSegment, TranscriptResult, VideoSummary, etc.)
│   ├── extractor.py              # Extracción de subtítulos vía youtube-transcript-api
│   ├── cleaner.py                # Fallback Whisper, chunking semántico y utilidades de audio
│   ├── summarizer.py             # Llamadas a OpenRouter + prompts de sistema
│   └── orchestrator.py           # Coordinador del pipeline completo
│
├── backend/                      # API REST (FastAPI)
│   ├── app.py                    # Configuración de la aplicación FastAPI + CORS
│   ├── routes.py                 # Endpoints REST (/api/summarize, /api/status, /api/results, /api/tasks)
│   ├── tasks.py                  # Ejecución asíncrona de tareas con callbacks de progreso
│   └── storage.py                # Almacenamiento en memoria de tareas (thread-safe)
│
├── frontend/                     # Interfaz web (React + Vite + MUI)
│   ├── index.html                # HTML principal
│   ├── vite.config.ts            # Configuración de Vite (proxy /api → localhost:8000)
│   ├── tsconfig.json             # TypeScript project references
│   ├── .oxlintrc.json            # Configuración de oxlint
│   ├── package.json              # Dependencias y scripts (dev, build, lint)
│   └── src/
│       ├── main.tsx              # Punto de entrada React con tema MUI
│       ├── App.tsx               # Componente principal (gestión de estado y polling)
│       ├── api.ts                # Cliente HTTP para la API REST
│       ├── types.ts              # Tipos TypeScript compartidos
│       └── components/           # Componentes de UI
│           ├── Layout.tsx
│           ├── URLInput.tsx
│           ├── TaskProgress.tsx
│           ├── SummaryResult.tsx
│           ├── GlobalSummary.tsx
│           ├── VideoCard.tsx
│           └── VideoPlayer.tsx
│
├── output/                       # Resúmenes generados (JSON, git-ignored)
│   ├── <video_id>_summary.json   # Resumen individual por video
│   └── combined_summary.json     # Resumen combinado multi-video
│
└── cache/                        # Audio descargado (MP3, git-ignored)
```

---

## Requisitos Previos e Instalación

### Prerrequisitos

- **Python 3.12** o superior
- **pip** (incluido con Python)
- **Node.js 18** o superior (solo para la web app)
- **FFmpeg** en el PATH del sistema
  - Linux: `sudo apt install ffmpeg`
  - macOS: `brew install ffmpeg`
  - Windows: descargar desde [ffmpeg.org](https://ffmpeg.org/download.html)
- **Cuenta en [OpenRouter](https://openrouter.ai)** (gratuita, 200 requests/día)
- **Git**

### Paso 1: Clonar el repositorio

```bash
git clone https://github.com/alvaro9-hue/Resumidor-de-videos
cd Resumidor-de-videos
```

### Paso 2: Entorno virtual y dependencias Python

```bash
cd resumidor-videos
python -m venv venv
source venv/bin/activate   # Linux/macOS
# venv\Scripts\activate    # Windows

pip install -r requirements.txt
```

### Paso 3: Variables de entorno

Copia el archivo de plantilla y edítalo con tu clave de OpenRouter:

```bash
cp .env.example .env
```

Contenido del archivo `.env`:

```env
# Obtén tu API key en: https://openrouter.ai/keys
# La capa gratuita permite 200 requests/día con el modelo nvidia/nemotron-3-ultra-550b-a55b:free
OPENROUTER_API_KEY=sk-or-v1-tu_api_key_aqui
```

### Paso 4a: Ejecutar la CLI

```bash
cd resumidor-videos
python main.py "https://www.youtube.com/watch?v=VIDEO_ID"
```

### Paso 4b: Ejecutar la Web App

**Terminal 1 — Backend:**

```bash
cd resumidor-videos
uvicorn backend.app:app --reload
```

**Terminal 2 — Frontend:**

```bash
cd resumidor-videos/frontend
npm install    # solo la primera vez
npm run dev
```

Backend: `http://localhost:8000`  
Frontend: `http://localhost:5173` (el proxy de Vite redirige `/api` a `:8000`)

### Producción

```bash
# Construir el frontend
cd resumidor-videos/frontend
npm run build    # tsc -b && vite build → genera dist/

# Servir con un servidor de producción (ej. con uvicorn + static files)
cd resumidor-videos
uvicorn backend.app:app --host 0.0.0.0 --port 8000
```

---

## Guía de Uso / Ejemplos

### CLI — Un solo video

```bash
python main.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
```

### CLI — Múltiples videos (procesamiento paralelo)

```bash
python main.py \
  "https://www.youtube.com/watch?v=ID1" \
  "https://www.youtube.com/watch?v=ID2" \
  "https://youtu.be/ID3"
```

### CLI — Salida esperada

```
=== FASE 1: Extraer subtítulos ===
  [OK] Título del Video (es) - 142 segmentos

=== FASE 2: Fallback Whisper ===
  (se omite si hay subtítulos)

=== FASE 3: Resumir con IA (1 videos) ===
  [RESUMEN] 3 chunk(s) para procesar...
    Procesando chunk 1/3...
    Procesando chunk 2/3...
    Procesando chunk 3/3...

=== FASE 4: Guardar resultados ===
  [GUARDADO] output/dQw4w9WgXcQ_summary.json
  [GUARDADO] output/combined_summary.json

=== COMPLETADO: 1 resumen(es) generado(s) ===
```

### API REST — Endpoints

| Método | Ruta | Descripción |
|---|---|---|
| `POST` | `/api/summarize` | Inicia una tarea de resumen |
| `GET` | `/api/status/{task_id}` | Consulta el estado de una tarea |
| `GET` | `/api/results/{task_id}` | Obtiene el resultado (cuando `status = "done"`) |
| `GET` | `/api/tasks` | Lista todas las tareas |

**Ejemplo — Iniciar tarea:**

```bash
curl -X POST http://localhost:8000/api/summarize \
  -H "Content-Type: application/json" \
  -d '{"urls": ["https://www.youtube.com/watch?v=dQw4w9WgXcQ"]}'

# Respuesta:
# {"task_id": "a1b2c3d4-...-..."}
```

**Ejemplo — Consultar estado (polling cada 2s):**

```bash
curl http://localhost:8000/api/status/a1b2c3d4-...-...

# Respuesta durante el procesamiento:
# {"status":"summarizing","progress":75,"message":"Summarizing videos (1/1)","video_count":1,"current_video":1}
```

**Ejemplo — Obtener resultado:**

```bash
curl http://localhost:8000/api/results/a1b2c3d4-...-...

# Respuesta (truncada):
# {"videos":[{"video_id":"dQw4w9WgXcQ","title":"...","summary":"...","blocks":[...],"key_points":[...],"tags":[...]}],"global_summary":"...","global_key_points":[...],"global_tags":[...]}
```

### Estructura del JSON de salida

```json
{
  "video_id": "dQw4w9WgXcQ",
  "title": "Título del Video",
  "url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
  "language": "es",
  "source": "youtube",
  "summary": "Resumen general del video en 3-5 párrafos...",
  "blocks": [
    {
      "title": "Introducción",
      "content": "Contenido detallado del bloque...",
      "timestamp": "00:00"
    }
  ],
  "key_points": ["Punto clave 1", "Punto clave 2"],
  "tags": ["videojuego", "mecánica", "gameplay"]
}
```

---

## Pruebas y Tests

Actualmente el proyecto **no cuenta con suite de tests automatizados** para la capa Python. El frontend tiene linting y type-checking configurados:

```bash
# Frontend — linting (oxlint)
cd resumidor-videos/frontend
npm run lint

# Frontend — type-check + build
npm run build   # ejecuta tsc -b && vite build
```

---

## Roadmap / Funcionalidades Futuras

- [ ] Soporte para más plataformas (Vimeo, Twitch, Dailymotion)
- [ ] Exportación a PDF y Markdown
- [ ] Selección de modelo OpenRouter configurable desde la UI
- [ ] Tests automatizados (pytest para Python, vitest para frontend)
- [ ] CI/CD con GitHub Actions (lint, test, build)
- [ ] Despliegue con Docker Compose
- [ ] Historial de tareas persistente (SQLite / PostgreSQL)
- [ ] Autenticación y manejo de usuarios
- [ ] Edición manual del resumen antes de exportar
- [ ] Soporte multi-idioma para los prompts de la IA

---

## Contribución

Las contribuciones son bienvenidas. Para enviar un Pull Request:

1. Haz fork del repositorio.
2. Crea una rama para tu feature: `git checkout -b feature/nueva-funcionalidad`.
3. Realiza tus cambios y asegúrate de que el linting pase (`npm run lint` en frontend).
4. Envía un PR con una descripción clara de los cambios.

### Licencia

Este proyecto está bajo la licencia **MIT**. Consulta el archivo `LICENSE` para más detalles.

---

## Autor y Agradecimientos

**Álvaro** — [GitHub](https://github.com/alvaro9-hue)

Desarrollado con:

- [youtube-transcript-api](https://github.com/jdepoix/youtube-transcript-api)
- [yt-dlp](https://github.com/yt-dlp/yt-dlp)
- [OpenAI Whisper](https://github.com/openai/whisper)
- [OpenRouter](https://openrouter.ai)
- [FastAPI](https://fastapi.tiangolo.com)
- [React](https://react.dev) + [MUI](https://mui.com) + [Vite](https://vitejs.dev)
