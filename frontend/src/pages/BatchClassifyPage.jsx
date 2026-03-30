import React, { useState, useRef } from "react";
import {
  Box, Button, CircularProgress, Alert, Typography, Paper,
  Chip, LinearProgress, Table, TableBody, TableCell,
  TableHead, TableRow,
} from "@mui/material";
import UploadFileIcon from "@mui/icons-material/UploadFile";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, Cell,
} from "recharts";
import { predictBatch } from "../services/classifyApi";

const COLORS = ["#1976d2", "#388e3c", "#f57c00", "#7b1fa2", "#c62828",
                 "#00838f", "#558b2f", "#e65100", "#4527a0", "#37474f"];

const LABEL_EMOJI = {
  airplane: "✈️", automobile: "🚗", bird: "🐦", cat: "🐱", deer: "🦌",
  dog: "🐶", frog: "🐸", horse: "🐴", ship: "🚢", truck: "🚛",
};

export default function BatchClassifyPage() {
  const [files, setFiles] = useState([]);
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const fileRef = useRef();

  const handleFiles = (newFiles) => {
    const arr = Array.from(newFiles);
    setFiles((prev) => {
      const existing = new Set(prev.map((f) => f.name));
      return [...prev, ...arr.filter((f) => !existing.has(f.name))];
    });
    setResults([]);
  };

  const handleClassify = async () => {
    if (!files.length) return;
    setLoading(true);
    setError("");
    setResults([]);
    try {
      const fd = new FormData();
      files.forEach((f) => fd.append("files", f));
      const r = await predictBatch(fd);
      setResults(r.data);
    } catch (e) {
      setError(e.response?.data?.detail || "Batch classification failed.");
    } finally {
      setLoading(false);
    }
  };

  // Distribution chart: count per label
  const distribution = results.reduce((acc, r) => {
    acc[r.label] = (acc[r.label] || 0) + 1;
    return acc;
  }, {});
  const chartData = Object.entries(distribution).map(([label, count]) => ({
    name: `${LABEL_EMOJI[label] || ""} ${label}`, count,
  }));

  return (
    <Box>
      {/* Drop zone */}
      <Paper
        variant="outlined"
        onClick={() => fileRef.current.click()}
        onDrop={(e) => { e.preventDefault(); handleFiles(e.dataTransfer.files); }}
        onDragOver={(e) => e.preventDefault()}
        sx={{
          p: 2.5, mb: 2, textAlign: "center", cursor: "pointer", borderStyle: "dashed",
          "&:hover": { bgcolor: "action.hover" },
        }}
      >
        <input ref={fileRef} type="file" hidden multiple accept=".jpg,.jpeg,.png,.bmp,.webp"
          onChange={(e) => handleFiles(e.target.files)} />
        <Box sx={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 1 }}>
          <UploadFileIcon color="action" />
          <Typography color="text.secondary">
            Drag & drop or click — upload multiple images
          </Typography>
        </Box>
      </Paper>

      {/* File chips */}
      {files.length > 0 && (
        <Box sx={{ display: "flex", flexWrap: "wrap", gap: 0.5, mb: 2 }}>
          {files.map((f) => (
            <Chip key={f.name} label={f.name} size="small"
              onDelete={() => setFiles((prev) => prev.filter((x) => x.name !== f.name))} />
          ))}
        </Box>
      )}

      <Button variant="contained" onClick={handleClassify}
        disabled={!files.length || loading}
        startIcon={loading ? <CircularProgress size={16} color="inherit" /> : null}
        sx={{ mb: 2 }}>
        {loading ? "Classifying..." : `Classify ${files.length} Image${files.length !== 1 ? "s" : ""}`}
      </Button>

      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

      {results.length > 0 && (
        <Box>
          {/* Distribution chart */}
          <Typography variant="subtitle2" gutterBottom>Label Distribution</Typography>
          <ResponsiveContainer width="100%" height={180}>
            <BarChart data={chartData} margin={{ top: 5, right: 20, bottom: 30, left: 0 }}>
              <XAxis dataKey="name" angle={-20} textAnchor="end" tick={{ fontSize: 11 }} />
              <YAxis allowDecimals={false} />
              <Tooltip />
              <Bar dataKey="count" radius={[4, 4, 0, 0]}>
                {chartData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
              </Bar>
            </BarChart>
          </ResponsiveContainer>

          {/* Results table */}
          <Paper variant="outlined" sx={{ mt: 2 }}>
            <Table size="small">
              <TableHead>
                <TableRow sx={{ bgcolor: "grey.50" }}>
                  <TableCell>#</TableCell>
                  <TableCell>File</TableCell>
                  <TableCell>Label</TableCell>
                  <TableCell>Confidence</TableCell>
                  <TableCell sx={{ minWidth: 120 }}>Bar</TableCell>
                </TableRow>
              </TableHead>
              <TableBody>
                {results.map((r, i) => (
                  <TableRow key={i} hover>
                    <TableCell>{i + 1}</TableCell>
                    <TableCell>
                      <Typography variant="body2" noWrap sx={{ maxWidth: 160 }}>{r.filename}</Typography>
                    </TableCell>
                    <TableCell>
                      <Chip label={`${LABEL_EMOJI[r.label] || ""} ${r.label}`}
                        size="small" color="primary" variant="outlined" />
                    </TableCell>
                    <TableCell>{r.confidence}%</TableCell>
                    <TableCell>
                      <LinearProgress variant="determinate" value={r.confidence}
                        sx={{ height: 6, borderRadius: 3 }} />
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </Paper>
        </Box>
      )}
    </Box>
  );
}
