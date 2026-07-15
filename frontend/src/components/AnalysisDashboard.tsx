import React from 'react';
import { CandidateTable } from './CandidateTable';
import { AnalysisResponse } from '../types';
import { ArrowLeft, Target } from 'lucide-react';

interface AnalysisDashboardProps {
  result: AnalysisResponse;
  onReset: () => void;
}

export const AnalysisDashboard: React.FC<AnalysisDashboardProps> = ({ result, onReset }) => {
  return (
    <div className="animate-fade-in w-full">
      <div className="mb-6 flex items-center justify-between">
        <div>
          <h2 className="text-xl font-semibold text-surface-900 dark:text-white tracking-tight">
            Analysis Results
          </h2>
          <p className="text-sm text-surface-500 mt-1">
            Ranked {result.data?.candidates.length || 0} candidates against the required skills.
          </p>
        </div>
        <button onClick={onReset} className="btn-secondary text-sm">
          <ArrowLeft className="w-4 h-4 mr-2" />
          New Analysis
        </button>
      </div>

      <div className="panel mb-8 p-4 bg-surface-50/50 dark:bg-white/5 border-surface-200 dark:border-white/10 flex flex-col md:flex-row gap-4 items-start md:items-center">
        <div className="flex items-center gap-2 text-surface-700 dark:text-surface-300 font-medium text-sm shrink-0">
          <Target className="w-4 h-4 text-accent-500" />
          <span>Extracted Skills:</span>
        </div>
        <div className="flex flex-wrap gap-2">
          {result.data?.jobDescriptionSkills.map((skill, index) => (
            <span
              key={index}
              className="px-2.5 py-1 text-xs font-medium bg-white dark:bg-surface-800 text-surface-700 dark:text-surface-300 border border-surface-200 dark:border-surface-700 rounded-md shadow-sm"
            >
              {skill}
            </span>
          ))}
        </div>
      </div>

      <div className="panel overflow-hidden">
        <CandidateTable candidates={result.data?.candidates || []} />
      </div>
    </div>
  );
};
