import axios from 'axios';

const apiBaseUrl = import.meta.env.VITE_API_BASE_URL || 'http://localhost:3001';

export const api = axios.create({
  baseURL: apiBaseUrl,
  timeout: 120000, // 2 minutes for heavy AI processing
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    // Standardize error format for components
    const customError = new Error(
      error.response?.data?.message || error.message || 'An unexpected error occurred'
    );
    (customError as any).details = error.response?.data?.details;
    return Promise.reject(customError);
  }
);
