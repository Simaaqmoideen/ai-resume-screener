import React from 'react';

interface ScoreBarProps {
  score: number;
  height?: string;
  showText?: boolean;
}

export const ScoreBar: React.FC<ScoreBarProps> = ({ 
  score, 
  height = "h-1.5",
  showText = true 
}) => {
  const getColor = (s: number) => {
    if (s >= 80) return 'bg-emerald-500';
    if (s >= 60) return 'bg-amber-500';
    return 'bg-red-500';
  };

  const colorClass = getColor(score);

  return (
    <div className="flex items-center gap-2 w-full">
      <div className={`w-full bg-surface-200 dark:bg-surface-800 rounded-full overflow-hidden ${height}`}>
        <div 
          className={`h-full ${colorClass} rounded-full transition-all duration-1000 ease-out`}
          style={{ 
            width: '0%', 
            '--score-width': `${score}%` 
          } as React.CSSProperties}
          ref={(el) => {
            if (el) {
              setTimeout(() => {
                el.style.width = el.style.getPropertyValue('--score-width');
              }, 50);
            }
          }}
        />
      </div>
      {showText && (
        <span className="text-xs font-medium text-surface-600 dark:text-surface-400 tabular-nums min-w-[2rem]">
          {Math.round(score)}%
        </span>
      )}
    </div>
  );
};
