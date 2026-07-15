import React, { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { UploadCloud, FileText, X } from 'lucide-react';

interface UploadZoneProps {
  files: File[];
  onFilesChange: (files: File[]) => void;
}

export const UploadZone: React.FC<UploadZoneProps> = ({ files, onFilesChange }) => {
  const onDrop = useCallback((acceptedFiles: File[]) => {
    const pdfFiles = acceptedFiles.filter(file => file.type === 'application/pdf');
    if (pdfFiles.length > 0) {
      onFilesChange([...files, ...pdfFiles]);
    }
  }, [files, onFilesChange]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'application/pdf': ['.pdf'] },
  });

  const removeFile = (indexToRemove: number) => {
    onFilesChange(files.filter((_, index) => index !== indexToRemove));
  };

  return (
    <div className="panel h-full flex flex-col">
      <div className="px-4 py-3 border-b border-surface-200 dark:border-white/10 flex items-center justify-between bg-surface-50/50 dark:bg-white/5">
        <div className="flex items-center gap-2">
          <UploadCloud className="w-4 h-4 text-surface-500" />
          <h3 className="text-sm font-medium text-surface-700 dark:text-surface-300">
            Resumes (PDF)
          </h3>
        </div>
        <span className="text-xs text-surface-500 font-medium bg-surface-200 dark:bg-white/10 px-2 py-0.5 rounded-full">
          {files.length}
        </span>
      </div>
      
      <div className="p-4 flex flex-col gap-4 flex-1">
        <div
          {...getRootProps()}
          className={`relative overflow-hidden group cursor-pointer border border-dashed rounded-lg transition-colors p-6 flex flex-col items-center justify-center text-center
            ${isDragActive 
              ? 'border-accent-500 bg-accent-50 dark:bg-accent-950/20' 
              : 'border-surface-300 dark:border-surface-700 hover:border-surface-400 dark:hover:border-surface-500 hover:bg-surface-50 dark:hover:bg-white/5'
            }
          `}
        >
          <input {...getInputProps()} />
          
          <div className={`p-3 rounded-full mb-3 transition-colors ${
            isDragActive 
              ? 'bg-accent-100 dark:bg-accent-900/50 text-accent-600 dark:text-accent-400' 
              : 'bg-surface-100 dark:bg-surface-800 text-surface-500 dark:text-surface-400 group-hover:bg-surface-200 dark:group-hover:bg-surface-700'
          }`}>
            <UploadCloud className="w-6 h-6" />
          </div>
          
          <p className="text-sm font-medium text-surface-700 dark:text-surface-300 mb-1">
            {isDragActive ? 'Drop PDFs here' : 'Click or drag PDFs here'}
          </p>
          <p className="text-xs text-surface-500">
            Maximum 10 files per analysis
          </p>
        </div>

        {files.length > 0 && (
          <div className="flex-1 overflow-y-auto pr-2 space-y-2">
            {files.map((file, index) => (
              <div 
                key={`${file.name}-${index}`}
                className="flex items-center justify-between p-2.5 rounded-md bg-surface-50 dark:bg-surface-800/50 border border-surface-200 dark:border-white/5 group"
              >
                <div className="flex items-center gap-3 overflow-hidden">
                  <FileText className="w-4 h-4 text-surface-400 shrink-0" />
                  <div className="flex flex-col overflow-hidden">
                    <span className="text-sm font-medium text-surface-700 dark:text-surface-200 truncate">
                      {file.name}
                    </span>
                    <span className="text-xs text-surface-500">
                      {(file.size / 1024 / 1024).toFixed(2)} MB
                    </span>
                  </div>
                </div>
                <button
                  onClick={(e) => {
                    e.stopPropagation();
                    removeFile(index);
                  }}
                  className="p-1.5 text-surface-400 hover:text-red-500 hover:bg-red-50 dark:hover:bg-red-500/10 rounded-md transition-colors opacity-0 group-hover:opacity-100"
                >
                  <X className="w-4 h-4" />
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};
