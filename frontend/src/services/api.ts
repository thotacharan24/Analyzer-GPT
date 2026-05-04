import axios from 'axios';

const API_BASE_URL = 'http://127.0.0.1:8002';

export const uploadFile = async (file: File) => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await axios.post(`${API_BASE_URL}/upload`, formData);
  return response.data;
};

export const analyze = async (question: string) => {
  const response = await axios.post(`${API_BASE_URL}/analyze`, { question });
  return response.data;
};

export const analyzeData = async (question: string) => {
  const response = await axios.post(`${API_BASE_URL}/analyze-data`, { question });
  return response.data;
};

export const executeCode = async (code: string) => {
  const response = await axios.post(`${API_BASE_URL}/execute-code`, { code });
  return response.data;
};