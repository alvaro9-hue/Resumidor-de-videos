import type { TaskInfo, SummaryResult } from "./types";

const BASE = "/api";

export async function startTask(urls: string[]): Promise<{ task_id: string }> {
  const res = await fetch(`${BASE}/summarize`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ urls }),
  });
  if (!res.ok) throw new Error(`Error al iniciar tarea: ${res.statusText}`);
  return res.json();
}

export async function getTaskStatus(taskId: string): Promise<TaskInfo> {
  const res = await fetch(`${BASE}/status/${taskId}`);
  if (!res.ok) throw new Error(`Error al obtener estado: ${res.statusText}`);
  return res.json();
}

export async function getTaskResult(taskId: string): Promise<SummaryResult> {
  const res = await fetch(`${BASE}/results/${taskId}`);
  if (!res.ok) throw new Error(`Error al obtener resultado: ${res.statusText}`);
  return res.json();
}
