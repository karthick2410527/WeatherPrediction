import axios from 'axios';

const axiosInstance = axios.create({
  baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000',
  headers: {
    'Content-Type': 'application/json',
  },
});

export const getForecast = (lat, lon) =>
  axiosInstance.get('/forecast', {
    params: { lat, lon },
  });