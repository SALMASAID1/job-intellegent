import { Briefcase, Clock, TrendingUp, Sparkles, X, Heart, Loader2 } from 'lucide-react';
import { Card, Badge, Button } from './UI';
import { cn } from '../lib/utils';
import { motion, AnimatePresence } from 'motion/react';
import { useState } from 'react';
import { getMatchAnalysis } from '../services/geminiService';

export const JobCard = ({ job, onApply, onSave }) => {
  const [showInsight, setShowInsight] = useState(false);
  const [isSaved, setIsSaved] = useState(false);
  const [insightText, setInsightText] = useState("");
  const [insightReason, setInsightReason] = useState("");
  const [isAnalyzing, setIsAnalyzing] = useState(false);

  const fetchAnalysis = async () => {
    setShowInsight(true);
    if (!insightText && !isAnalyzing && job && job.profile) {
      setIsAnalyzing(true);
      try {
        const res = await getMatchAnalysis(job, job.profile);
        setInsightText(res.matchReason);
        setInsightReason(`Computed Match: ${res.matchScore}%`);
      } catch (err) {
        console.error(err);
        setInsightText("Analysis currently unavailable. System uplink restricted.");
      } finally {
        setIsAnalyzing(false);
      }
    }
  };

  const handleSave = (e) => {
    e.stopPropagation();
    const nextSaved = !isSaved;
    setIsSaved(nextSaved);
    onSave?.(job);
  };

  const getMatchTheme = (score) => {
    if (score >= 90) return { border: 'border-l-green-500', text: 'text-green-600' };
    if (score >= 80) return { border: 'border-l-blue-500', text: 'text-blue-600' };
    return { border: 'border-l-amber-500', text: 'text-amber-600' };
  };

  const theme = getMatchTheme(job.matchScore);

  return (
    <>
      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        whileHover={{ y: -2 }}
        className="group"
      >
        <Card className={cn(
          "p-5 flex flex-col gap-4 border-l-4 transition-all duration-300 relative overflow-hidden",
          theme.border,
          "group-hover:shadow-[0_20px_25px_-5px_rgba(0,0,0,0.1),0_8px_10px_-6px_rgba(0,0,0,0.1)] group-hover:border-slate-300 dark:group-hover:border-slate-700"
        )}>
          <div className="absolute top-0 right-0 w-24 h-24 bg-blue-500/5 blur-2xl -mr-12 -mt-12 group-hover:bg-blue-500/10 transition-all duration-500"></div>

          <div className="flex justify-between items-start relative z-10">
            <div className="flex-1 min-w-0">
              <div className="flex items-center gap-2">
                <h4 className="font-bold text-slate-900 dark:text-slate-100 group-hover:text-blue-600 transition-colors text-sm tracking-tight">{job.title}</h4>
                {job.isGeminiMatch && (
                  <span className="px-1.5 py-0.5 bg-blue-100 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400 text-[8px] font-black uppercase tracking-widest rounded flex items-center gap-0.5 whitespace-nowrap">
                    <Sparkles className="w-2 h-2" /> Gemini Match
                  </span>
                )}
              </div>
              <div className="flex items-center gap-1.5 mt-1">
                <span className="text-[10px] font-black text-slate-400 uppercase tracking-widest">{job.company}</span>
                <span className="w-1 h-1 bg-slate-200 dark:bg-slate-800 rounded-full"></span>
                <span className="text-[10px] font-bold text-slate-400 uppercase tracking-widest">{job.location}</span>
              </div>
            </div>
            <div className="text-right shrink-0">
              <div className={cn("text-xl font-black leading-none tracking-tighter", theme.text)}>
                {job.matchScore}%
              </div>
              <div className="text-[10px] uppercase font-black text-slate-300 dark:text-slate-600 mt-1 tracking-widest">Index</div>
            </div>
          </div>

          <div className="flex items-center gap-3 text-[10px] font-black uppercase tracking-widest text-slate-500 dark:text-slate-400 relative z-10">
            <span className="bg-slate-50 dark:bg-slate-800 px-2 py-1 rounded-lg text-slate-700 dark:text-slate-300 border border-slate-100 dark:border-slate-700">{job.salary || 'Competitive Salary'}</span>
            <div className="flex items-center gap-1.5 text-slate-300 dark:text-slate-600">
              <Clock className="w-3.5 h-3.5" />
              {job.postedDate}
            </div>
            <div className="ml-auto flex items-center gap-3">
              <button
                onClick={fetchAnalysis}
                className="text-blue-600 dark:text-blue-400 hover:text-blue-700 dark:hover:text-blue-300 font-black transition-colors"
              >
                Analyze
              </button>
              <button
                onClick={(e) => {
                  e.stopPropagation();
                  if (job.url) {
                    window.open(job.url, '_blank');
                  } else {
                    onApply?.(job);
                  }
                }}
                className="text-green-600 dark:text-green-400 hover:text-green-700 dark:hover:text-green-300 font-black transition-colors"
              >
                Apply
              </button>
              <button
                onClick={handleSave}
                className={cn(
                  "transition-all active:scale-125",
                  isSaved ? "text-red-500 scale-110" : "text-slate-300 dark:text-slate-700 hover:text-red-400"
                )}
              >
                <Heart className={cn("w-4 h-4", isSaved && "fill-current")} />
              </button>
            </div>
          </div>

          <div className="flex flex-wrap gap-2 relative z-10">
            {job.skills.slice(0, 4).map(skill => (
              <Badge key={skill} color="slate" className="bg-slate-50/50 dark:bg-slate-800/50 group-hover:border-slate-300 dark:group-hover:border-slate-700 transition-colors">
                {skill}
              </Badge>
            ))}
            {job.skills.length > 4 && (
              <span className="text-[9px] font-black text-slate-300 dark:text-slate-600 flex items-center self-center">+ {job.skills.length - 4}</span>
            )}
          </div>
        </Card>
      </motion.div>

      <AnimatePresence>
        {showInsight && (
          <div 
            className="fixed inset-0 z-[200] flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-md"
            onClick={() => setShowInsight(false)}
          >
            <motion.div
              initial={{ opacity: 0, scale: 0.95, y: 30 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.95, y: 30 }}
              className="bg-white dark:bg-slate-900 rounded-3xl shadow-[0_32px_64px_-12px_rgba(0,0,0,0.3)] w-full max-w-md overflow-hidden border border-slate-200 dark:border-slate-800"
              onClick={(e) => e.stopPropagation()}
            >
              <div className="p-5 max-h-[75vh] overflow-y-auto">
                <div className="flex justify-between items-center mb-5">
                  <div className="flex items-center gap-2">
                    <div className="p-1.5 bg-blue-100 dark:bg-blue-900/30 rounded-lg">
                      <Sparkles className="w-4 h-4 text-blue-600 dark:text-blue-400" />
                    </div>
                    <h4 className="font-bold text-slate-900 dark:text-white text-sm">Match Context</h4>
                  </div>
                  <button onClick={() => setShowInsight(false)} className="p-1 hover:bg-slate-100 dark:hover:bg-slate-800 rounded-full transition-colors">
                    <X className="w-4 h-4 text-slate-400" />
                  </button>
                </div>

                <div className="space-y-4">
                  <div>
                    <h5 className="text-[10px] font-bold text-slate-400 uppercase tracking-widest mb-2">Job Description</h5>
                    <div className="p-3 bg-slate-50 dark:bg-slate-800/40 rounded-xl border border-slate-100 dark:border-slate-800">
                      {job?.description ? (
                        <p className="text-[11px] text-slate-600 dark:text-slate-400 whitespace-pre-wrap leading-relaxed">
                          {job.description}
                        </p>
                      ) : (
                        <p className="text-[11px] text-slate-400 leading-relaxed">
                          No description is available for this job.
                        </p>
                      )}
                    </div>
                  </div>

                  <div className="p-3 bg-blue-50 dark:bg-blue-900/20 rounded-xl border border-blue-100 dark:border-blue-800">
                    <div className="flex items-center justify-between mb-1.5">
                      <span className="text-[11px] font-bold text-blue-900 dark:text-blue-300 uppercase">Analysis Confidence</span>
                      <span className="text-sm font-black text-blue-600 dark:text-blue-400">{job.matchScore}%</span>
                    </div>
                    <div className="h-1.5 w-full bg-blue-100 dark:bg-blue-900/30 rounded-full overflow-hidden">
                      <div className="h-full bg-blue-600 dark:bg-blue-400 rounded-full" style={{ width: `${job.matchScore}%` }} />
                    </div>
                  </div>

                  <div className="text-[13px] text-slate-600 dark:text-slate-400 leading-snug">
                    {isAnalyzing ? (
                      <div className="flex items-center gap-2 py-4">
                        <Loader2 className="w-4 h-4 animate-spin text-blue-500" />
                        <span className="text-[10px] font-black uppercase tracking-widest text-slate-400">Scanning Profile Matrix...</span>
                      </div>
                    ) : (
                      <p>{insightText || `Based on your profile, your experience with ${job.skills[0]} and ${job.skills[1]} makes you a highly relevant candidate for this role.`}</p>
                    )}
                  </div>

                  {insightReason && (
                    <div>
                      <h5 className="text-[10px] font-bold text-slate-400 uppercase tracking-widest mb-2">Relatable Experience</h5>
                      <div className="space-y-2">
                        <div className="flex gap-2 items-start">
                          <div className="w-1 h-8 bg-blue-500 rounded-full shrink-0" />
                          <p className="text-[11px] text-slate-500 dark:text-slate-400">{insightReason}</p>
                        </div>
                      </div>
                    </div>
                  )}
                  {job.url && (
                    <div className="p-3 bg-slate-50 dark:bg-slate-800/40 rounded-xl border border-slate-100 dark:border-slate-800">
                      <h5 className="text-[9px] font-black text-slate-400 uppercase tracking-widest mb-1.5">Direct Source Link</h5>
                      <a 
                        href={job.url} 
                        target="_blank" 
                        rel="noreferrer" 
                        className="text-[10px] text-blue-600 dark:text-blue-400 font-bold hover:underline break-all block"
                      >
                        {job.url}
                      </a>
                    </div>
                  )}
                </div>

                <Button 
                  className="w-full mt-6 bg-slate-900 dark:bg-white text-white dark:text-slate-900 rounded-2xl h-12 text-[11px] font-black uppercase tracking-widest hover:scale-[1.02] active:scale-95 transition-all shadow-xl shadow-blue-500/10" 
                  size="sm" 
                  onClick={() => {
                    if (job.url) {
                      window.open(job.url, '_blank');
                    } else {
                      onApply?.(job);
                    }
                  }}
                >
                  Apply Instantly
                </Button>
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </>
  );
};
