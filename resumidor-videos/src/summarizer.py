import json
import os
import time
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(Path(__file__).resolve().parent.parent / ".env")
from src.models import TranscriptResult, VideoSummary, SummaryBlock


OPENROUTER_API_KEY = os.environ.get("OPENROUTER_API_KEY", "")
OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
MODEL = "nvidia/nemotron-3-ultra-550b-a55b:free"
MAX_CHARS_PER_CHUNK = 12000
MAX_RETRIES = 3
RETRY_DELAY = 5


SUMMARY_SYSTEM_PROMPT = """Eres un asistente experto en resumir videos de videojuegos. Tu tarea es analizar la transcripción de un fragmento de video (chunk) y generar un resumen estructurado en español.

Debes responder ÚNICAMENTE con la cadena de texto del objeto JSON. Está ABSOLUTAMENTE PROHIBIDO incluir bloques de código de markdown (como ```json ... ```), texto introductorio, ni notas al final. El resultado debe ser directamente parseable.

Estructura exacta del JSON:
{
  "summary": "Resumen general del fragmento. Ajusta la longitud (1-3 párrafos) según la cantidad de información real del texto, evitando relleno.",
  "blocks": [
    {
      "title": "Título del bloque temático",
      "content": "Contenido detallado y específico de lo que ocurre en este bloque.",
      "timestamp": "MM:SS"
    }
  ],
  "key_points": ["Punto clave conciso y accionable 1", "Punto clave 2"],
  "tags": ["videojuego", "mecánica", "modo_de_juego"]
}

Reglas críticas:
1. Contenido de los bloques: Organiza la información de forma lógica y cronológica según el fragmento.
2. Timestamps: Si la transcripción incluye marcas de tiempo, úsalas para el campo "timestamp". Si no las incluye, usa "00:00" o el tiempo relativo estimado.
3. Continuidad: Si el texto indica que es continuación de una idea anterior, añade "(continuación)" al título del bloque correspondiente.
4. Puntos clave: Máximo 10, enfocados en datos útiles (estrategias, parches, lore, mecánicas analizadas).
5. Formato JSON: Asegúrate de escapar correctamente las comillas internas (usando \") en los textos para no romper la estructura del JSON."""

COMBINE_SYSTEM_PROMPT = """Eres un asistente experto en combinar múltiples resúmenes parciales de un video de videojuegos en un único resumen definitivo, coherente y perfectamente estructurado en español.

Debes responder ÚNICAMENTE con la cadena de texto del objeto JSON. Está ABSOLUTAMENTE PROHIBIDO incluir bloques de código de markdown (como ```json ... ```), texto introductorio, ni notas al final. El resultado debe ser directamente parseable.

Estructura exacta del JSON:
{
  "summary": "Resumen general completo, fluido y perfectamente cohesionado de todo el video (entre 3 y 5 párrafos).",
  "blocks": [
    {
      "title": "Título del bloque temático unificado",
      "content": "Contenido detallado sin redundancias.",
      "timestamp": "MM:SS"
    }
  ],
  "key_points": ["Punto clave principal 1", "Punto clave principal 2"],
  "tags": ["videojuego_principal", "etiqueta_general_1", "etiqueta_general_2"]
}

Reglas críticas de unificación:
1. Eliminación de duplicados: Fusiona la información repetida entre los diferentes fragmentos en una sola narrativa fluida.
2. Cronología de Bloques: Organiza los elementos de la lista "blocks" en estricto orden cronológico basándote en sus "timestamp". Si dos bloques de diferentes fragmentos hablan del mismo tema continuo, fusiónalos en un solo bloque con el timestamp de inicio.
3. Puntos clave globales: Selecciona únicamente los 5-10 puntos más importantes e impactantes de todo el video. Elimina los que sean secundarios o muy específicos de un solo fragmento intrascedente.
4. Limpieza de etiquetas: Reúne todas las tags, elimina duplicados, corrige discrepancias de formato (usa snake_case o minúsculas homogéneas) y conserva un máximo de 6-8 tags globales.
5. Formato JSON: Revisa que todas las comillas internas de los textos estén correctamente escapadas (\") para garantizar que el JSON sea válido."""


def _call_openrouter(messages: list[dict], retries: int = MAX_RETRIES) -> dict | None:
    if not OPENROUTER_API_KEY:
        print("    [ERROR] OPENROUTER_API_KEY no configurada")
        return None

    client = OpenAI(base_url=OPENROUTER_BASE_URL, api_key=OPENROUTER_API_KEY)

    for attempt in range(retries):
        try:
            kwargs = {
                "model": MODEL,
                "messages": messages,
                "temperature": 0.3,
                "max_tokens": 8192,
            }

            response = client.chat.completions.create(**kwargs)
            content = response.choices[0].message.content

            if content is None:
                finish = response.choices[0].finish_reason
                raise ValueError(f"respuesta vacía (finish_reason: {finish})")

            content = content.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            return json.loads(content)
        except Exception as e:
            print(f"    [RETRY {attempt + 1}/{retries}] Error: {e}")
            if attempt < retries - 1:
                time.sleep(RETRY_DELAY)
    return None


def summarize_chunk(chunk_text: str, chunk_index: int, total_chunks: int) -> dict | None:
    is_partial = total_chunks > 1
    prefix = f" (parte {chunk_index + 1} de {total_chunks})" if is_partial else ""

    user_msg = f"Resume el siguiente fragmento de transcripción de un video de videojuegos{prefix}:\n\n{chunk_text}"

    messages = [
        {"role": "system", "content": SUMMARY_SYSTEM_PROMPT},
        {"role": "user", "content": user_msg},
    ]

    return _call_openrouter(messages)


def combine_chunks(chunks_results: list[dict]) -> dict | None:
    if len(chunks_results) == 1:
        return chunks_results[0]

    combined_text = "\n\n".join(
        f"=== PARTE {i + 1} ===\n"
        f"Resumen: {r.get('summary', '')}\n"
        f"Bloques: {json.dumps(r.get('blocks', []), ensure_ascii=False)}\n"
        f"Puntos clave: {', '.join(r.get('key_points', []))}"
        for i, r in enumerate(chunks_results)
    )

    user_msg = f"Combina los siguientes resúmenes parciales del mismo video en un único resumen coherente:\n\n{combined_text}"

    messages = [
        {"role": "system", "content": COMBINE_SYSTEM_PROMPT},
        {"role": "user", "content": user_msg},
    ]

    return _call_openrouter(messages)


def summarize(transcript: TranscriptResult) -> VideoSummary | None:
    from src.cleaner import clean_and_chunk

    chunks = clean_and_chunk(transcript, MAX_CHARS_PER_CHUNK)
    print(f"  [RESUMEN] {len(chunks)} chunk(s) para procesar...")

    chunk_results = []
    for i, chunk in enumerate(chunks):
        print(f"    Procesando chunk {i + 1}/{len(chunks)}...")
        result = summarize_chunk(chunk, i, len(chunks))
        if result is None:
            print(f"    [FAIL] Chunk {i + 1} falló")
            return None
        chunk_results.append(result)

    final = combine_chunks(chunk_results)
    if final is None:
        print("    [FAIL] No se pudo combinar los chunks")
        return None

    blocks = []
    for b in final.get("blocks", []):
        blocks.append(SummaryBlock(
            title=b.get("title", ""),
            content=b.get("content", ""),
            timestamp=b.get("timestamp"),
        ))

    return VideoSummary(
        video_id=transcript.video_id,
        title=transcript.title,
        url=transcript.url,
        language=transcript.language,
        source=transcript.source,
        summary=final.get("summary", ""),
        blocks=blocks,
        key_points=final.get("key_points", []),
        tags=final.get("tags", []),
    )
