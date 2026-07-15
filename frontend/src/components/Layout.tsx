import React from 'react';
import { ThemeToggle } from './ThemeToggle';
import { Layers } from 'lucide-react';

interface LayoutProps {
  children: React.ReactNode;
}

export const Layout: React.FC<LayoutProps> = ({ children }) => {
  return (
    <div className="min-h-screen flex flex-col font-sans selection:bg-accent-500/30">
      <header className="sticky top-0 z-50 bg-white/80 dark:bg-background-dark/80 backdrop-blur-md border-b border-surface-200 dark:border-white/10 px-6 py-3 flex items-center justify-between">
        <div className="flex items-center gap-2.5">
          <div className="p-1.5 bg-surface-900 dark:bg-white rounded-md flex items-center justify-center">
            <Layers className="w-4 h-4 text-white dark:text-surface-950" />
          </div>
          <h1 className="text-sm font-semibold tracking-tight text-surface-900 dark:text-white">
            ResumeAI
          </h1>
        </div>
        <ThemeToggle />
      </header>

      <main className="flex-1 w-full max-w-7xl mx-auto px-6 py-10">
        {children}
      </main>

      <footer className="py-8 text-center text-xs text-surface-400 dark:text-surface-600 border-t border-surface-200 dark:border-white/5">
        &copy; {new Date().getFullYear()} ResumeAI System.
      </footer>
    </div>
  );
};
