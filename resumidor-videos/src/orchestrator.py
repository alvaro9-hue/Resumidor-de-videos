import json
import os
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from src.models import TranscriptResult, VideoSummary, CombinedSummary
from src.extractor import extract
from src.cleaner import whisper_fallback_for
from src.summarizer import summarize


OUTPUT_DIR = Path(__file__).resolve().parent.parent / "output"


def _process_single(transcript: TranscriptResult) -> VideoSummary | None:
    try:
        return summarize(transcript)
    except Exception as e:
        print(f"  [ERROR] Resumen falló para {transcript.video_id}: {e}")
        return None


def _save_json(data: dict, filename: str):
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUTPUT_DIR / filename
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"  [GUARDADO] {path}")


def process_videos(
    urls: list[str],
    max_workers: int = 3,
    progress_callback: callable = None,
) -> CombinedSummary | None:
    n = len(urls)

    if progress_callback:
        progress_callback({"phase": "extracting", "current": 0, "total": n})

    print("=== FASE 1: Extraer subtítulos ===")
    transcripts = extract(urls)

    if progress_callback:
        progress_callback({"phase": "extracting", "current": n, "total": n})
        progress_callback({"phase": "transcribing", "current": 0, "total": n})

    print("\n=== FASE 2: Fallback Whisper ===")
    transcripts = whisper_fallback_for(transcripts, urls)

    if progress_callback:
        progress_callback({"phase": "transcribing", "current": n, "total": n})

    valid = [(i, t) for i, t in enumerate(transcripts) if t is not None]
    failed_count = len(urls) - len(valid)

    if failed_count > 0:
        print(f"\n  {failed_count} video(s) sin transcripción disponible (omitidos)")

    if not valid:
        print("\n[ERROR] Ningún video pudo ser procesado.")
        if progress_callback:
            progress_callback({"phase": "error", "current": 0, "total": n})
        return None

    print(f"\n=== FASE 3: Resumir con IA ({len(valid)} videos) ===")
    summaries = [None] * len(transcripts)

    if progress_callback:
        progress_callback({"phase": "summarizing", "current": 0, "total": len(valid)})

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {
            executor.submit(_process_single, t): i
            for i, t in valid
        }
        done = 0
        for future in as_completed(futures):
            idx = futures[future]
            try:
                summaries[idx] = future.result()
            except Exception as e:
                print(f"  [ERROR] Video en índice {idx}: {e}")
            done += 1
            if progress_callback:
                progress_callback({"phase": "summarizing", "current": done, "total": len(valid)})

    valid_summaries = [s for s in summaries if s is not None]

    if not valid_summaries:
        print("\n[ERROR] No se generó ningún resumen.")
        if progress_callback:
            progress_callback({"phase": "error", "current": 0, "total": n})
        return None

    print(f"\n=== FASE 4: Guardar resultados ===")
    combined = CombinedSummary(
        videos=valid_summaries,
        global_summary="",
        global_key_points=[],
        global_tags=[],
    )

    for vs in valid_summaries:
        _save_json(vs.model_dump(), f"{vs.video_id}_summary.json")

    combined_data = combined.model_dump()

    if len(valid_summaries) > 1:
        combined_data["global_summary"] = " ".join(
            vs.summary for vs in valid_summaries
        )
        all_kp = []
        all_tags = []
        for vs in valid_summaries:
            all_kp.extend(vs.key_points)
            all_tags.extend(vs.tags)
        combined_data["global_key_points"] = list(dict.fromkeys(all_kp))
        combined_data["global_tags"] = list(dict.fromkeys(all_tags))

    _save_json(combined_data, "combined_summary.json")

    print(f"\n=== COMPLETADO: {len(valid_summaries)} resumen(es) generado(s) ===")
    if progress_callback:
        progress_callback({"phase": "done", "current": len(valid_summaries), "total": len(valid_summaries)})
    return combined
