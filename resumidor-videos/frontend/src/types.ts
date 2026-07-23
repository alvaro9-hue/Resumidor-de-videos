type TaskStatus = "pending" | "extracting" | "transcribing" | "summarizing" | "done" | "error";

interface TaskInfo {
  task_id: string;
  status: TaskStatus;
  progress: number;
  message: string;
  video_count: number;
  current_video: number;
}

interface SummaryResult {
  videos: VideoSummary[];
  global_summary?: string;
  global_key_points?: string[];
  global_tags?: string[];
}

interface VideoSummary {
  video_id: string;
  title: string;
  url: string;
  summary: string;
  blocks: SummaryBlock[];
  key_points: string[];
  tags: string[];
}

interface SummaryBlock {
  title: string;
  content: string;
  timestamp?: string;
}

interface ClipInfo {
  videoId: string;
  start: number;
}

export type { TaskStatus, TaskInfo, SummaryResult, VideoSummary, SummaryBlock, ClipInfo };
