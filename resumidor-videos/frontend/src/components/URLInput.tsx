import { useState } from "react";
import { Box, TextField, Button, Typography } from "@mui/material";

interface URLInputProps {
  onSubmit: (urls: string[]) => void;
  disabled: boolean;
}

export default function URLInput({ onSubmit, disabled }: URLInputProps) {
  const [value, setValue] = useState("");

  const handleSubmit = () => {
    const urls = value
      .split("\n")
      .map((s) => s.trim())
      .filter((s) => s.length > 0);
    if (urls.length === 0) return;
    onSubmit(urls);
  };

  return (
    <Box>
      <Typography variant="h5" gutterBottom sx={{ fontWeight: 600 }}>
        Resumir Videos de YouTube
      </Typography>
      <Typography variant="body2" color="text.secondary" sx={{ mb: 2 }}>
        Ingresa una o más URLs de YouTube (una por línea)
      </Typography>
      <TextField
        fullWidth
        multiline
        minRows={4}
        maxRows={10}
        placeholder="https://www.youtube.com/watch?v=..."
        value={value}
        onChange={(e) => setValue(e.target.value)}
        disabled={disabled}
        sx={{ mb: 2 }}
      />
      <Button
        variant="contained"
        size="large"
        onClick={handleSubmit}
        disabled={disabled || value.trim().length === 0}
      >
        Resumir
      </Button>
    </Box>
  );
}
