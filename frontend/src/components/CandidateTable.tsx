import React from 'react';
import { CandidateResult } from '../types';
import { CandidateRow } from './CandidateRow';

interface CandidateTableProps {
  candidates: CandidateResult[];
}

export const CandidateTable: React.FC<CandidateTableProps> = ({ candidates }) => {
  return (
    <div className="w-full overflow-x-auto">
      <table className="w-full text-left text-sm border-collapse">
        <thead className="bg-surface-50/50 dark:bg-surface-900/50 border-b border-surface-200 dark:border-white/10">
          <tr>
            <th className="py-3 px-4 font-medium text-surface-500 dark:text-surface-400 w-12 text-center">Rank</th>
            <th className="py-3 px-4 font-medium text-surface-500 dark:text-surface-400">Candidate</th>
            <th className="py-3 px-4 font-medium text-surface-500 dark:text-surface-400 w-32">Overall Match</th>
            <th className="py-3 px-4 font-medium text-surface-500 dark:text-surface-400 hidden md:table-cell w-32">Skills</th>
            <th className="py-3 px-4 font-medium text-surface-500 dark:text-surface-400 hidden md:table-cell w-32">Experience</th>
            <th className="py-3 px-4 w-12"></th>
          </tr>
        </thead>
        <tbody className="divide-y divide-surface-200 dark:divide-white/5">
          {candidates.map((candidate) => (
            <CandidateRow key={candidate.filename} candidate={candidate} />
          ))}
        </tbody>
      </table>
    </div>
  );
};
