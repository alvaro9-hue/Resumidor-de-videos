import { Dialog, DialogContent, IconButton, Box } from "@mui/material";
import CloseIcon from "@mui/icons-material/Close";

interface VideoPlayerProps {
  videoId: string;
  start: number;
  onClose: () => void;
}

const CLIP_DURATION = 30;

export default function VideoPlayer({ videoId, start, onClose }: VideoPlayerProps) {
  const end = start + CLIP_DURATION;
  const src = `https://www.youtube.com/embed/${videoId}?start=${start}&end=${end}&autoplay=1`;

  return (
    <Dialog open onClose={onClose} maxWidth="md" fullWidth>
      <Box sx={{ position: "relative" }}>
        <IconButton
          onClick={onClose}
          sx={{ position: "absolute", top: 8, right: 8, zIndex: 1, color: "white" }}
        >
          <CloseIcon />
        </IconButton>
        <DialogContent sx={{ p: 0, aspectRatio: "16 / 9" }}>
          <iframe
            src={src}
            title="Video clip"
            width="100%"
            height="100%"
            allow="autoplay; encrypted-media"
            allowFullScreen
            style={{ border: 0, display: "block" }}
          />
        </DialogContent>
      </Box>
    </Dialog>
  );
}
