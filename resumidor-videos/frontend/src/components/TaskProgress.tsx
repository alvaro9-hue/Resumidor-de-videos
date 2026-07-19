import {
  Stepper,
  Step,
  StepLabel,
  LinearProgress,
  Typography,
  Alert,
} from "@mui/material";
import type { TaskInfo } from "../types";

const STEPS: Record<string, number> = {
  pending: 0,
  extracting: 0,
  transcribing: 1,
  summarizing: 2,
  done: 3,
  error: -1,
};

interface TaskProgressProps {
  task: TaskInfo;
}

export default function TaskProgress({ task }: TaskProgressProps) {
  const activeStep = STEPS[task.status] ?? 0;

  if (task.status === "error") {
    return (
      <Alert severity="error" sx={{ mt: 3 }}>
        {task.message || "Ocurrió un error durante el procesamiento"}
      </Alert>
    );
  }

  return (
    <>
      <LinearProgress
        variant="determinate"
        value={task.progress}
        sx={{ mt: 3, mb: 1, height: 8, borderRadius: 4 }}
      />
      <Stepper activeStep={activeStep} alternativeLabel sx={{ mb: 2 }}>
        {["Extrayendo", "Transcribiendo", "Resumiendo", "Completado"].map(
          (label) => (
            <Step key={label}>
              <StepLabel>{label}</StepLabel>
            </Step>
          )
        )}
      </Stepper>
      <Typography variant="body2" color="text.secondary" sx={{ textAlign: "center" }}>
        {task.message}
        {task.video_count > 1 &&
          ` (${task.current_video}/${task.video_count} videos)`}
      </Typography>
    </>
  );
}
