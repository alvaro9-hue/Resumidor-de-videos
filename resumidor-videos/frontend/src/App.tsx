import { useState, useRef, useCallback } from "react";
import { Alert } from "@mui/material";
import type { TaskInfo, SummaryResult } from "./types";
import { startTask, getTaskStatus, getTaskResult } from "./api";
import Layout from "./components/Layout";
import URLInput from "./components/URLInput";
import TaskProgress from "./components/TaskProgress";
import SummaryResultView from "./components/SummaryResult";

export default function App() {
  const [task, setTask] = useState<TaskInfo | null>(null);
  const [result, setResult] = useState<SummaryResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const pollingRef = useRef<ReturnType<typeof setInterval> | null>(null);

  const stopPolling = useCallback(() => {
    if (pollingRef.current) {
      clearInterval(pollingRef.current);
      pollingRef.current = null;
    }
  }, []);

  const pollTask = useCallback(
    (taskId: string) => {
      pollingRef.current = setInterval(async () => {
        try {
          const info = await getTaskStatus(taskId);
          setTask(info);
          if (info.status === "done") {
            stopPolling();
            const res = await getTaskResult(taskId);
            setResult(res);
          } else if (info.status === "error") {
            stopPolling();
          }
        } catch {
          stopPolling();
          setError("Error al consultar el estado de la tarea");
        }
      }, 2000);
    },
    []
  );

  const handleSubmit = async (urls: string[]) => {
    setError(null);
    setResult(null);
    setTask(null);
    try {
      const info = await startTask(urls);
      setTask(info);
      pollTask(info.task_id);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Error desconocido");
    }
  };

  return (
    <Layout>
      <URLInput onSubmit={handleSubmit} disabled={task !== null && task.status !== "error" && task.status !== "done"} />
      {error && (
        <Alert severity="error" sx={{ mt: 2 }}>
          {error}
        </Alert>
      )}
      {task && task.status !== "done" && task.status !== "error" && (
        <TaskProgress task={task} />
      )}
      {result && <SummaryResultView result={result} />}
    </Layout>
  );
}
