import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const getHealth = () => axios.get('http://localhost:8000/health');

export const getPredictions = (ticker) => api.get(`/predictions/ticker/${ticker}`);

export const createPrediction = (ticker) => api.post(`/predictions/?ticker=${ticker}`);

export const getStockData = (ticker) => api.get(`/stocks/${ticker}`);

export const getStockHistory = (ticker, period = '1mo') => api.get(`/stocks/${ticker}/history?period=${period}`);

export const getChatResponse = (message, ticker, history) => 
  api.post('/chat/', { message, ticker, history });

export const getBlockchainStatus = () => api.get('/blockchain/status');

export const getLedger = () => api.get('/blockchain/ledger');

export default api;
