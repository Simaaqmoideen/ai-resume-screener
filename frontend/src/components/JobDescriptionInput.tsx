import React from 'react';
import { AlignLeft } from 'lucide-react';

interface JobDescriptionInputProps {
  value: string;
  onChange: (val: string) => void;
}

export const JobDescriptionInput: React.FC<JobDescriptionInputProps> = ({ value, onChange }) => {
  return (
    <div className="panel h-full flex flex-col overflow-hidden">
      <div className="px-4 py-3 border-b border-surface-200 dark:border-white/10 flex items-center gap-2 bg-surface-50/50 dark:bg-white/5">
        <AlignLeft className="w-4 h-4 text-surface-500" />
        <h3 className="text-sm font-medium text-surface-700 dark:text-surface-300">
          Job Description
        </h3>
      </div>
      <div className="p-4 flex-1">
        <textarea
          value={value}
          onChange={(e) => onChange(e.target.value)}
          placeholder="Paste the target job description here. The AI will extract key skills, requirements, and context..."
          className="w-full h-full min-h-[250px] lg:min-h-full resize-none bg-transparent border-none focus:ring-0 text-sm text-surface-800 dark:text-surface-200 placeholder-surface-400 p-0 leading-relaxed"
          spellCheck={false}
        />
      </div>
    </div>
  );
};
