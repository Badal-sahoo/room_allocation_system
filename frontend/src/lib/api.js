// Single axios instance + shared error/download helpers for every feature.
import axios from "axios";

export const API = "http://localhost:8000/api";

export const api = axios.create({ baseURL: API });

export const getErrorMessage = (error) => {
  if (error.response?.data?.error) return error.response.data.error;
  if (error.response?.data) return JSON.stringify(error.response.data);
  return error.message || "Unknown system failure.";
};

// Turns a blob response into a browser download.
export const saveBlob = (data, filename) => {
  const url = window.URL.createObjectURL(new Blob([data]));
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
};
