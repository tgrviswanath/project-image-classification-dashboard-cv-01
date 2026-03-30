import axios from "axios";

const api = axios.create({ baseURL: process.env.REACT_APP_API_URL || "http://localhost:8000" });

export const predictImage = (formData) =>
  api.post("/api/v1/predict", formData, { headers: { "Content-Type": "multipart/form-data" } });

export const predictBatch = (formData) =>
  api.post("/api/v1/predict/batch", formData, { headers: { "Content-Type": "multipart/form-data" } });
