import { useState } from "react";
import {
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Typography,
  Chip,
  Box,
  Link,
  Button,
} from "@mui/material";
import ExpandMoreIcon from "@mui/icons-material/ExpandMore";
import PlayArrowIcon from "@mui/icons-material/PlayArrow";
import type { VideoSummary } from "../types";
import { extractVideoId, parseTimestamp } from "../utils/clip";
import VideoPlayer from "./VideoPlayer";

interface VideoCardProps {
  video: VideoSummary;
}

export default function VideoCard({ video }: VideoCardProps) {
  const [expanded, setExpanded] = useState(false);
  const [clip, setClip] = useState<{ start: number } | null>(null);
  const videoId = extractVideoId(video.url);

  return (
    <>
      <Accordion expanded={expanded} onChange={() => setExpanded(!expanded)}>
        <AccordionSummary expandIcon={<ExpandMoreIcon />}>
          <Box sx={{ flex: 1 }}>
            <Typography variant="subtitle1" sx={{ fontWeight: 600 }}>
              {video.title || video.video_id}
            </Typography>
            <Link
              href={video.url}
              target="_blank"
              rel="noopener"
              variant="caption"
              color="text.secondary"
              onClick={(e) => e.stopPropagation()}
            >
              {video.url}
            </Link>
          </Box>
        </AccordionSummary>
        <AccordionDetails>
          <Typography variant="body1" sx={{ mb: 2 }}>
            {video.summary}
          </Typography>
          {video.blocks.length > 0 && (
            <>
              <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 600 }}>
                Bloques del resumen
              </Typography>
              {video.blocks.map((block, i) => (
                <Box key={i} sx={{ mb: 1.5 }}>
                  <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
                    <Typography variant="subtitle2" color="primary">
                      {block.title}
                      {block.timestamp && ` — ${block.timestamp}`}
                    </Typography>
                    {block.timestamp && videoId && (
                      <Button
                        size="small"
                        variant="outlined"
                        startIcon={<PlayArrowIcon />}
                        onClick={() => setClip({ start: parseTimestamp(block.timestamp!) })}
                      >
                        Clip
                      </Button>
                    )}
                  </Box>
                  <Typography variant="body2">{block.content}</Typography>
                </Box>
              ))}
            </>
          )}
        {video.key_points.length > 0 && (
          <>
            <Typography variant="subtitle2" gutterBottom sx={{ fontWeight: 600, mt: 2 }}>
              Puntos clave
            </Typography>
            <Box component="ul" sx={{ m: 0, pl: 2 }}>
              {video.key_points.map((kp, i) => (
                <Typography key={i} component="li" variant="body2">
                  {kp}
                </Typography>
              ))}
            </Box>
          </>
        )}
        {video.tags.length > 0 && (
          <Box sx={{ mt: 1, display: "flex", gap: 0.5, flexWrap: "wrap" }}>
            {video.tags.map((tag) => (
              <Chip key={tag} label={tag} size="small" variant="outlined" />
            ))}
          </Box>
        )}
      </AccordionDetails>
    </Accordion>
      {clip && videoId && (
        <VideoPlayer
          videoId={videoId}
          start={clip.start}
          onClose={() => setClip(null)}
        />
      )}
    </>
  );
}
