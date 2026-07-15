import React, { useState } from 'react';
import { Layout } from './components/Layout';
import { JobDescriptionInput } from './components/JobDescriptionInput';
import { UploadZone } from './components/UploadZone';
import { AnalysisDashboard } from './components/AnalysisDashboard';
import { LoadingSpinner } from './components/LoadingSpinner';
import { Toast } from './components/Toast';
import { useApi } from './hooks/useApi';
import { useToast } from './hooks/useToast';
import { AnalysisResponse } from './types';
import { Sparkles } from 'lucide-react';

function App() {
  const [jobDescription, setJobDescription] = useState('');
  const [files, setFiles] = useState<File[]>([]);
  const [analysisResult, setAnalysisResult] = useState<AnalysisResponse | null>(null);
  
  const { loading, rankResumes } = useApi();
  const { toasts, addToast, removeToast } = useToast();

  const handleAnalyze = async () => {
    if (!jobDescription.trim()) {
      addToast('Please enter a job description.', 'error');
      return;
    }
    if (files.length === 0) {
      addToast('Please upload at least one resume.', 'error');
      return;
    }

    const result = await rankResumes(jobDescription, files);
    
    if (result && result.success) {
      setAnalysisResult(result);
      addToast('Analysis completed.', 'success');
    } else {
      addToast('Analysis failed. Please try again.', 'error');
    }
  };

  const handleReset = () => {
    setAnalysisResult(null);
    setFiles([]);
    setJobDescription('');
  };

  return (
    <Layout>
      <div className="fixed bottom-6 right-6 z-50 flex flex-col items-end space-y-2">
        {toasts.map((toast) => (
          <Toast key={toast.id} {...toast} onClose={removeToast} />
        ))}
      </div>

      {!analysisResult ? (
        <div className="animate-fade-in w-full max-w-5xl mx-auto space-y-10">
          
          <div className="max-w-2xl">
            <h2 className="text-2xl md:text-3xl font-semibold tracking-tight text-surface-900 dark:text-white mb-3">
              Candidate Analysis
            </h2>
            <p className="text-sm md:text-base text-surface-500 dark:text-surface-400">
              Upload resumes and provide a job description. The AI engine will parse, vector-match, and rank candidates instantly.
            </p>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-[1fr_400px] gap-8 items-start">
            <div className="flex flex-col h-full">
              <JobDescriptionInput value={jobDescription} onChange={setJobDescription} />
            </div>
            <div className="flex flex-col h-full">
              <UploadZone files={files} onFilesChange={setFiles} />
            </div>
          </div>
          
          <div className="pt-4 border-t border-surface-200 dark:border-white/10 flex items-center justify-between">
            <p className="text-xs text-surface-400">
              {files.length > 0 ? `${files.length} file(s) ready for analysis.` : 'Waiting for files...'}
            </p>
            <button
              onClick={handleAnalyze}
              disabled={loading}
              className="btn-primary"
            >
              {loading ? (
                <div className="flex items-center gap-2">
                  <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin"></div>
                  <span className="text-sm">Analyzing</span>
                </div>
              ) : (
                <div className="flex items-center gap-2">
                  <Sparkles className="w-4 h-4" />
                  <span className="text-sm">Run Analysis</span>
                </div>
              )}
            </button>
          </div>
          
          {loading && (
            <div className="fixed inset-0 z-40 bg-white/50 dark:bg-background-dark/50 backdrop-blur-sm flex items-center justify-center">
              <LoadingSpinner />
            </div>
          )}

        </div>
      ) : (
        <AnalysisDashboard result={analysisResult} onReset={handleReset} />
      )}
    </Layout>
  );
}

export default App;
