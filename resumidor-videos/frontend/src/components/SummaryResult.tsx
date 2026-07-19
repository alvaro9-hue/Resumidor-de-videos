import { Box, Typography } from "@mui/material";
import type { SummaryResult as SummaryResultType } from "../types";
import GlobalSummary from "./GlobalSummary";
import VideoCard from "./VideoCard";

interface SummaryResultProps {
  result: SummaryResultType;
}

export default function SummaryResult({ result }: SummaryResultProps) {
  return (
    <Box sx={{ mt: 4 }}>
      <Typography variant="h5" gutterBottom sx={{ fontWeight: 600 }}>
        Resultados
      </Typography>
      <GlobalSummary result={result} />
      {result.videos.map((video) => (
        <Box key={video.video_id} sx={{ mb: 1.5 }}>
          <VideoCard video={video} />
        </Box>
      ))}
    </Box>
  );
}
