import { useState, useCallback } from 'react';
import { api } from '../utils/api';
import { AnalysisResponse } from '../types';

export const useApi = () => {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const rankResumes = useCallback(async (jobDescription: string, files: File[]): Promise<AnalysisResponse | null> => {
    setLoading(true);
    setError(null);
    
    try {
      const formData = new FormData();
      formData.append('jobDescription', jobDescription);
      files.forEach((file) => {
        formData.append('resumes', file);
      });

      const response = await api.post<AnalysisResponse>('/api/analysis/rank', formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      return response.data;
    } catch (err: any) {
      setError(err.message || 'An error occurred during analysis');
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  return { loading, error, rankResumes };
};
