import React from 'react';
import { cn } from '../lib/utils';

interface ButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: 'primary' | 'secondary' | 'outline' | 'ghost' | 'glass';
  size?: 'sm' | 'md' | 'lg';
}

export const Button = ({ 
  children, 
  className, 
  variant = 'primary', 
  size = 'md', 
  ...props 
}: ButtonProps) => {
  const variants = {
    primary: 'bg-blue-600 text-white hover:bg-blue-700 shadow-lg shadow-blue-500/20 active:shadow-none border border-blue-500',
    secondary: 'bg-white dark:bg-slate-800 text-slate-700 dark:text-slate-200 border border-slate-200 dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-700 hover:border-slate-300 dark:hover:border-slate-600 shadow-sm',
    outline: 'border border-blue-600 text-blue-600 hover:bg-blue-50 dark:hover:bg-blue-900/20 transition-colors',
    ghost: 'text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800 hover:text-slate-900 dark:hover:text-slate-100',
    glass: 'bg-white/10 backdrop-blur-md text-white border border-white/20 hover:bg-white/20 transition-all'
  };

  const sizes = {
    sm: 'px-3 py-1.5 text-[10px] uppercase font-bold tracking-widest',
    md: 'px-4 py-2 text-xs font-bold uppercase tracking-wide',
    lg: 'px-8 py-4 text-sm font-black uppercase tracking-widest'
  };

  return (
    <button 
      className={cn(
        'rounded-xl transition-all duration-200 active:scale-[0.97] disabled:opacity-50 disabled:pointer-events-none inline-flex items-center justify-center gap-2 select-none',
        variants[variant],
        sizes[size],
        className
      )}
      {...props}
    >
      {children}
    </button>
  );
};

export const Card = ({ 
  children, 
  className,
  variant = 'default',
  ...props
}: React.HTMLAttributes<HTMLDivElement> & { 
  variant?: 'default' | 'glass' | 'flush'
}) => {
  const variants = {
    default: 'bg-white dark:bg-slate-900 border border-slate-200/60 dark:border-slate-800 shadow-[0_2px_4px_-1px_rgba(0,0,0,0.06),0_1px_2px_-1px_rgba(0,0,0,0.06)] hover:shadow-[0_10px_15px_-3px_rgba(0,0,0,0.06),0_4px_6px_-4px_rgba(0,0,0,0.06)] dark:hover:border-slate-700',
    glass: 'bg-white/80 dark:bg-slate-900/80 backdrop-blur-xl border border-white/40 dark:border-slate-800 shadow-sm',
    flush: 'bg-transparent border-none shadow-none'
  };

  return (
    <div 
      className={cn('rounded-2xl overflow-hidden transition-all duration-300', variants[variant], className)}
      {...props}
    >
      {children}
    </div>
  );
};

export const Badge = ({ children, className, color = 'blue' }: { children: React.ReactNode; className?: string; color?: 'blue' | 'slate' | 'green' | 'amber' }) => {
  const colors = {
    blue: 'bg-blue-50 dark:bg-blue-900/20 text-blue-700 dark:text-blue-400 border-blue-100 dark:border-blue-800',
    slate: 'bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400 border-slate-200/50 dark:border-slate-700',
    green: 'bg-green-50 dark:bg-green-900/20 text-green-700 dark:text-green-400 border-green-100 dark:border-green-800',
    amber: 'bg-amber-50 dark:bg-amber-900/20 text-amber-700 dark:text-amber-400 border-amber-100 dark:border-amber-800'
  };

  return (
    <span className={cn('px-2.5 py-0.5 rounded-lg text-[9px] font-black uppercase tracking-widest border', colors[color], className)}>
      {children}
    </span>
  );
};

