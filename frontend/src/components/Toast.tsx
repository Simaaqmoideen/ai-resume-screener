import React from 'react';
import { CheckCircle, AlertCircle, Info, X } from 'lucide-react';

interface ToastProps {
  id: string;
  message: string;
  type: 'success' | 'error' | 'info';
  onClose: (id: string) => void;
}

export const Toast: React.FC<ToastProps> = ({ id, message, type, onClose }) => {
  const icons = {
    success: <CheckCircle className="w-5 h-5 text-green-500" />,
    error: <AlertCircle className="w-5 h-5 text-red-500" />,
    info: <Info className="w-5 h-5 text-blue-500" />,
  };

  const backgrounds = {
    success: 'bg-green-50 dark:bg-green-900/20 border-green-200 dark:border-green-800',
    error: 'bg-red-50 dark:bg-red-900/20 border-red-200 dark:border-red-800',
    info: 'bg-blue-50 dark:bg-blue-900/20 border-blue-200 dark:border-blue-800',
  };

  return (
    <div className={`flex items-center gap-3 p-4 mb-3 border rounded-lg shadow-lg animate-slide-up ${backgrounds[type]}`}>
      {icons[type]}
      <p className="text-sm font-medium text-surface-800 dark:text-surface-100 flex-1">{message}</p>
      <button onClick={() => onClose(id)} className="text-surface-400 hover:text-surface-600 dark:hover:text-surface-200">
        <X className="w-4 h-4" />
      </button>
    </div>
  );
};
