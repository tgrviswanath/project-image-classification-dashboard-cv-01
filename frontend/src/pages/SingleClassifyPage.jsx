import React, { useState, useRef } from "react";
import {
  Box, Button, CircularProgress, Alert, Typography, Paper,
  Chip, LinearProgress,
} from "@mui/material";
import UploadFileIcon from "@mui/icons-material/UploadFile";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell,
} from "recharts";
import { predictImage } from "../services/classifyApi";

const COLORS = ["#1976d2", "#388e3c", "#f57c00"];

const LABEL_EMOJI = {
  airplane: "✈️", automobile: "🚗", bird: "🐦", cat: "🐱", deer: "🦌",
  dog: "🐶", frog: "🐸", horse: "🐴", ship: "🚢", truck: "🚛",
};

export default function SingleClassifyPage() {
  const [preview, setPreview] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const fileRef = useRef();

  const handleFile = async (file) => {
    if (!file) return;
    setPreview(URL.createObjectURL(file));
    setResult(null);
    setError("");
    setLoading(true);
    try {
      const fd = new FormData();
      fd.append("file", file);
      const r = await predictImage(fd);
      setResult(r.data);
    } catch (e) {
      setError(e.response?.data?.detail || "Classification failed.");
    } finally {
      setLoading(false);
    }
  };

  const chartData = result?.top3.map((t) => ({
    name: `${LABEL_EMOJI[t.label] || ""} ${t.label}`,
    confidence: t.confidence,
  })) || [];

  return (
    <Box>
      {/* Drop zone */}
      <Paper
        variant="outlined"
        onClick={() => fileRef.current.click()}
        onDrop={(e) => { e.preventDefault(); handleFile(e.dataTransfer.files[0]); }}
        onDragOver={(e) => e.preventDefault()}
        sx={{
          p: 3, mb: 2, textAlign: "center", cursor: "pointer", borderStyle: "dashed",
          "&:hover": { bgcolor: "action.hover" },
        }}
      >
        <input ref={fileRef} type="file" hidden accept=".jpg,.jpeg,.png,.bmp,.webp"
          onChange={(e) => handleFile(e.target.files[0])} />
        {loading
          ? <CircularProgress size={28} />
          : <Box sx={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 1 }}>
              <UploadFileIcon color="action" />
              <Typography color="text.secondary">
                Drag & drop or click — JPG / PNG / BMP / WEBP
              </Typography>
            </Box>
        }
      </Paper>

      {/* Image preview */}
      {preview && (
        <Box sx={{ display: "flex", justifyContent: "center", mb: 2 }}>
          <img src={preview} alt="preview"
            style={{ maxHeight: 220, maxWidth: "100%", borderRadius: 8, border: "1px solid #e0e0e0" }} />
        </Box>
      )}

      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

      {result && (
        <Paper variant="outlined" sx={{ p: 2.5 }}>
          {/* Top prediction */}
          <Box sx={{ display: "flex", alignItems: "center", gap: 1, mb: 1.5 }}>
            <Typography variant="h5">
              {LABEL_EMOJI[result.label] || "🖼️"}
            </Typography>
            <Chip label={result.label.toUpperCase()} color="primary" size="medium" />
            <Typography variant="body2" color="text.secondary">
              {result.confidence}% confidence
            </Typography>
          </Box>
          <LinearProgress
            variant="determinate" value={result.confidence}
            sx={{ height: 8, borderRadius: 4, mb: 2 }}
          />

          {/* Top 3 bar chart */}
          <Typography variant="subtitle2" gutterBottom>Top 3 Predictions</Typography>
          <ResponsiveContainer width="100%" height={160}>
            <BarChart data={chartData} layout="vertical"
              margin={{ top: 0, right: 30, bottom: 0, left: 80 }}>
              <XAxis type="number" domain={[0, 100]} unit="%" tick={{ fontSize: 11 }} />
              <YAxis type="category" dataKey="name" tick={{ fontSize: 12 }} width={80} />
              <Tooltip formatter={(v) => `${v}%`} />
              <Bar dataKey="confidence" radius={[0, 4, 4, 0]}>
                {chartData.map((_, i) => <Cell key={i} fill={COLORS[i]} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </Paper>
      )}
    </Box>
  );
}
