import React, { useState } from 'react';
import { CandidateResult } from '../types';
import { ScoreBar } from './ScoreBar';
import { ChevronDown, ChevronUp, FileText, CheckCircle2, XCircle, FileSearch } from 'lucide-react';

interface CandidateRowProps {
  candidate: CandidateResult;
}

export const CandidateRow: React.FC<CandidateRowProps> = ({ candidate }) => {
  const [expanded, setExpanded] = useState(false);
  const overallScore = Math.round(candidate.overall_score);

  return (
    <>
      <tr 
        className="group hover:bg-surface-50 dark:hover:bg-white/[0.02] transition-colors cursor-pointer"
        onClick={() => setExpanded(!expanded)}
      >
        <td className="py-4 px-4 text-center">
          <span className="inline-flex items-center justify-center w-6 h-6 rounded-md bg-surface-100 dark:bg-surface-800 text-surface-700 dark:text-surface-300 font-semibold text-xs border border-surface-200 dark:border-surface-700">
            {candidate.rank}
          </span>
        </td>
        <td className="py-4 px-4">
          <div className="flex items-center gap-3">
            <div className="p-2 rounded-md bg-accent-50 dark:bg-accent-500/10 text-accent-600 dark:text-accent-400">
              <FileText className="w-4 h-4" />
            </div>
            <div>
              <div className="font-medium text-surface-900 dark:text-white group-hover:text-accent-600 dark:group-hover:text-accent-400 transition-colors">
                {candidate.candidate_name}
              </div>
              <div className="text-xs text-surface-500 truncate max-w-[150px] md:max-w-[200px]">
                {candidate.filename}
              </div>
            </div>
          </div>
        </td>
        <td className="py-4 px-4">
          <div className="flex items-center gap-3">
            <span className="font-semibold text-surface-900 dark:text-white tabular-nums">{overallScore}%</span>
            <div className="w-full max-w-[80px]">
              <ScoreBar score={overallScore} height="h-1.5" />
            </div>
          </div>
        </td>
        <td className="py-4 px-4 hidden md:table-cell">
          <ScoreBar score={Math.round(candidate.score_breakdown.technical_skills_score)} height="h-1.5" showText={false} />
        </td>
        <td className="py-4 px-4 hidden md:table-cell">
          <ScoreBar score={Math.round(candidate.score_breakdown.experience_relevance_score)} height="h-1.5" showText={false} />
        </td>
        <td className="py-4 px-4 text-right">
          <button className="text-surface-400 hover:text-surface-700 dark:hover:text-surface-300 transition-colors">
            {expanded ? <ChevronUp className="w-5 h-5" /> : <ChevronDown className="w-5 h-5" />}
          </button>
        </td>
      </tr>
      
      {/* Expanded Content Details */}
      {expanded && (
        <tr className="bg-surface-50/50 dark:bg-surface-900/30 border-b border-surface-200 dark:border-white/5 animate-fade-in">
          <td colSpan={6} className="py-6 px-6 md:px-12">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
              
              <div className="space-y-6">
                <div>
                  <h4 className="text-xs font-semibold text-surface-500 uppercase tracking-wider mb-3 flex items-center gap-2">
                    <CheckCircle2 className="w-4 h-4 text-emerald-500" />
                    Matched Keywords
                  </h4>
                  <div className="flex flex-wrap gap-2">
                    {candidate.matched_keywords.length > 0 ? (
                      candidate.matched_keywords.map((k, i) => (
                        <span key={i} className="px-2 py-1 bg-emerald-50 dark:bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 border border-emerald-200 dark:border-emerald-500/20 rounded-md text-xs font-medium">
                          {k}
                        </span>
                      ))
                    ) : (
                      <span className="text-sm text-surface-500">None found</span>
                    )}
                  </div>
                </div>

                <div>
                  <h4 className="text-xs font-semibold text-surface-500 uppercase tracking-wider mb-3 flex items-center gap-2">
                    <FileSearch className="w-4 h-4 text-accent-500" />
                    Extracted Skills
                  </h4>
                  <p className="text-sm text-surface-700 dark:text-surface-300 leading-relaxed bg-white dark:bg-surface-900 p-4 rounded-lg border border-surface-200 dark:border-white/5">
                    {candidate.extracted_skills.join(", ") || "No skills extracted."}
                  </p>
                </div>
              </div>

              <div className="space-y-6">
                <div>
                  <h4 className="text-xs font-semibold text-surface-500 uppercase tracking-wider mb-3 flex items-center gap-2">
                    <XCircle className="w-4 h-4 text-red-500" />
                    Missing Keywords
                  </h4>
                  <div className="flex flex-wrap gap-2">
                    {candidate.missing_keywords.length > 0 ? (
                      candidate.missing_keywords.map((k, i) => (
                        <span key={i} className="px-2 py-1 bg-red-50 dark:bg-red-500/10 text-red-700 dark:text-red-400 border border-red-200 dark:border-red-500/20 rounded-md text-xs font-medium">
                          {k}
                        </span>
                      ))
                    ) : (
                      <span className="text-sm text-surface-500">None</span>
                    )}
                  </div>
                </div>

                <div>
                  <h4 className="text-xs font-semibold text-surface-500 uppercase tracking-wider mb-3 flex items-center gap-2">
                    <FileSearch className="w-4 h-4 text-accent-500" />
                    Experience Keywords
                  </h4>
                  <p className="text-sm text-surface-700 dark:text-surface-300 leading-relaxed bg-white dark:bg-surface-900 p-4 rounded-lg border border-surface-200 dark:border-white/5">
                    {candidate.experience_keywords.join(", ") || "No experience keywords found."}
                  </p>
                </div>
              </div>
              
            </div>
          </td>
        </tr>
      )}
    </>
  );
};
