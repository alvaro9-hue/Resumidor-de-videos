import { Box, Typography, Chip, Paper } from "@mui/material";
import type { SummaryResult } from "../types";

interface GlobalSummaryProps {
  result: SummaryResult;
}

export default function GlobalSummary({ result }: GlobalSummaryProps) {
  if (!result.global_summary && !result.global_key_points?.length) return null;

  return (
    <Paper sx={{ p: 3, mb: 3, bgcolor: "primary.main", color: "primary.contrastText" }}>
      {result.global_summary && (
        <>
          <Typography variant="h6" gutterBottom sx={{ fontWeight: 700 }}>
            Resumen Global
          </Typography>
          <Typography variant="body1" sx={{ mb: 2 }}>
            {result.global_summary}
          </Typography>
        </>
      )}
      {result.global_key_points && result.global_key_points.length > 0 && (
        <>
          <Typography variant="subtitle1" gutterBottom sx={{ fontWeight: 600 }}>
            Puntos clave globales
          </Typography>
          <Box component="ul" sx={{ m: 0, pl: 2 }}>
            {result.global_key_points.map((kp, i) => (
              <Typography key={i} component="li" variant="body2">
                {kp}
              </Typography>
            ))}
          </Box>
        </>
      )}
      {result.global_tags && result.global_tags.length > 0 && (
        <Box sx={{ mt: 1, display: "flex", gap: 0.5, flexWrap: "wrap" }}>
          {result.global_tags.map((tag) => (
            <Chip key={tag} label={tag} size="small" />
          ))}
        </Box>
      )}
    </Paper>
  );
}
