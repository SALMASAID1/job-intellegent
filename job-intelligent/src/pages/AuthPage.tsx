import React, { useState } from 'react';
import { Button, Card } from '../components/UI';
import { Upload, Mail, Lock, Github, Linkedin, Chrome, ArrowRight, Loader2 } from 'lucide-react';
import { motion } from 'motion/react';
import { parseCV } from '../services/geminiService';
import { UserProfile } from '../types';
import { cn } from '../lib/utils';

interface AuthPageProps {
  onAuth: (user: UserProfile) => void;
}

export const AuthPage = ({ onAuth }: AuthPageProps) => {
  const [isLogin, setIsLogin] = useState(true);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setIsUploading(true);
    setUploadProgress(20);

    setTimeout(() => setUploadProgress(60), 1000);
    
    setTimeout(async () => {
      setUploadProgress(100);
      try {
        const mockCV = "Alex Johnson, Senior Software Engineer with 6 years experience in React, Node.js and TypeScript. I love building interfaces.";
        const extracted = await parseCV(mockCV);
        
        onAuth({
          name: extracted.name || "Alex Johnson",
          role: extracted.role || "Software Engineer",
          skills: extracted.skills || ["React", "TypeScript"],
          experience: extracted.experience || "6 years",
          completeness: 85,
          bio: extracted.bio,
          resumeName: file.name
        });
      } catch (err) {
        console.error(err);
        onAuth({
          name: "User",
          role: "Professional",
          skills: ["Soft Skills"],
          experience: "Unknown",
          completeness: 50
        });
      }
    }, 2000);
  };

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 flex flex-col items-center justify-center p-4 font-sans text-slate-900 dark:text-slate-100 relative overflow-hidden transition-colors duration-300">
      {/* Decorative Background Elements */}
      <div className="absolute top-0 left-0 w-full h-full overflow-hidden pointer-events-none">
        <div className="absolute -top-24 -left-24 w-96 h-96 bg-blue-600/5 dark:bg-blue-600/10 rounded-full blur-3xl"></div>
        <div className="absolute top-1/2 -right-24 w-64 h-64 bg-blue-600/5 dark:bg-blue-600/10 rounded-full blur-3xl"></div>
      </div>

      <motion.div 
        initial={{ opacity: 0, y: 20 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.6, ease: "easeOut" }}
        className="w-full max-w-sm relative z-10"
      >
        <div className="text-center mb-10">
          <div className="inline-flex items-center justify-center w-14 h-14 bg-gradient-to-br from-blue-500 to-blue-700 rounded-2xl mb-5 shadow-2xl shadow-blue-500/30 ring-4 ring-white dark:ring-slate-900 font-extrabold uppercase tracking-tighter">
            <span className="text-white font-black text-2xl">J</span>
          </div>
          <h1 className="text-3xl font-black text-slate-900 dark:text-white tracking-tighter">Job-Intelligent</h1>
          <p className="text-[10px] font-black text-slate-400 mt-2 uppercase tracking-[0.3em]">AI-Powered Career Engine</p>
        </div>

        <Card className="p-8 border-slate-200/50 dark:border-slate-800 shadow-2xl shadow-slate-200/50 dark:shadow-slate-900/50">
          <div className="flex bg-slate-100 dark:bg-slate-800 p-1 rounded-xl mb-8">
            <button 
              onClick={() => setIsLogin(true)}
              className={cn(
                "flex-1 py-2 text-[10px] font-black uppercase tracking-widest rounded-lg transition-all",
                isLogin ? "bg-white dark:bg-slate-700 text-blue-600 dark:text-blue-400 shadow-sm" : "text-slate-400 hover:text-slate-600 font-bold"
              )}
            >
              Sign Up
            </button>
            <button 
              onClick={() => setIsLogin(false)}
              className={cn(
                "flex-1 py-2 text-[10px] font-black uppercase tracking-widest rounded-lg transition-all",
                !isLogin ? "bg-white dark:bg-slate-700 text-blue-600 dark:text-blue-400 shadow-sm" : "text-slate-400 hover:text-slate-600 font-bold"
              )}
            >
              Login
            </button>
          </div>

          <form className="space-y-5" onSubmit={(e) => e.preventDefault()}>
            <div className="space-y-1.5">
              <label className="text-[9px] font-black text-slate-400 uppercase tracking-[0.2em] ml-1">Identity UID</label>
              <div className="relative group">
                <div className="absolute left-3 top-1/2 -translate-y-1/2 w-8 h-8 rounded-lg bg-slate-50 dark:bg-slate-800 flex items-center justify-center group-focus-within:bg-blue-50 dark:group-focus-within:bg-blue-900/30 transition-colors">
                  <Mail className="w-3.5 h-3.5 text-slate-400 group-focus-within:text-blue-500" />
                </div>
                <input 
                  type="email" 
                  className="w-full pl-14 pr-4 py-3 text-xs font-bold bg-slate-50 dark:bg-slate-800/50 border border-slate-100 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 outline-none transition-all placeholder:text-slate-300 dark:placeholder:text-slate-600 placeholder:font-medium dark:text-white"
                  placeholder="name@nexus.io"
                />
              </div>
            </div>

            <div className="space-y-1.5">
              <label className="text-[9px] font-black text-slate-400 uppercase tracking-[0.2em] ml-1">Secure Key</label>
              <div className="relative group">
                <div className="absolute left-3 top-1/2 -translate-y-1/2 w-8 h-8 rounded-lg bg-slate-50 dark:bg-slate-800 flex items-center justify-center group-focus-within:bg-blue-50 dark:group-focus-within:bg-blue-900/30 transition-colors">
                  <Lock className="w-3.5 h-3.5 text-slate-400 group-focus-within:text-blue-500" />
                </div>
                <input 
                  type="password" 
                  className="w-full pl-14 pr-4 py-3 text-xs font-bold bg-slate-50 dark:bg-slate-800/50 border border-slate-100 dark:border-slate-800 rounded-xl focus:ring-2 focus:ring-blue-500/20 focus:border-blue-500 outline-none transition-all placeholder:text-slate-300 dark:placeholder:text-slate-600 placeholder:font-medium dark:text-white"
                  placeholder="••••••••"
                />
              </div>
            </div>

            {isLogin && (
              <div className="pt-2 animate-in fade-in slide-in-from-top-2">
                <div className="border-2 border-dashed border-slate-200 dark:border-slate-800 rounded-2xl p-8 bg-slate-50/50 dark:bg-slate-900/50 hover:bg-white dark:hover:bg-slate-800 hover:border-blue-400/50 hover:shadow-xl hover:shadow-blue-500/5 transition-all cursor-pointer relative group text-center overflow-hidden">
                  <input 
                    type="file" 
                    className="absolute inset-0 opacity-0 cursor-pointer z-20" 
                    onChange={handleFileUpload}
                    disabled={isUploading}
                  />
                  {isUploading ? (
                    <div className="flex flex-col items-center relative z-10">
                      <div className="p-3 bg-blue-100 dark:bg-blue-900/30 rounded-xl mb-3">
                        <Loader2 className="w-6 h-6 text-blue-600 dark:text-blue-400 animate-spin" />
                      </div>
                      <p className="text-[10px] font-black text-blue-600 dark:text-blue-400 uppercase tracking-[0.2em]">Processing Metadata...</p>
                      <div className="w-full h-1.5 bg-blue-50 dark:bg-slate-800 rounded-full mt-4 overflow-hidden border border-blue-100 dark:border-blue-900/50">
                        <motion.div 
                          className="h-full bg-blue-600 rounded-full" 
                          initial={{ width: 0 }}
                          animate={{ width: `${uploadProgress}%` }}
                        />
                      </div>
                    </div>
                  ) : (
                    <div className="relative z-10">
                      <div className="w-12 h-12 bg-white dark:bg-slate-800 rounded-2xl flex items-center justify-center mx-auto mb-3 shadow-md group-hover:scale-110 transition-transform duration-500">
                        <Upload className="w-5 h-5 text-slate-300 dark:text-slate-600 group-hover:text-blue-600 transition-colors" />
                      </div>
                      <p className="text-[11px] font-black text-slate-700 dark:text-slate-300 uppercase tracking-widest">Connect Resume Source</p>
                      <p className="text-[9px] text-slate-400 mt-2 uppercase font-bold tracking-tighter leading-relaxed">Auto-populate career graph & skills</p>
                    </div>
                  )}
                </div>
              </div>
            )}

            <Button className="w-full mt-4 h-12 rounded-xl group" onClick={() => onAuth({ name: "Alex Rivera", role: "Sr. Data Engineer", skills: ["Python", "Spark"], experience: "6 years", completeness: 85 })}>
              {isLogin ? 'Create Intelligence Profile' : 'Grant Index Access'}
              <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
            </Button>
          </form>

          <div className="relative my-8">
            <div className="absolute inset-0 flex items-center">
              <div className="w-full border-t border-slate-100 dark:border-slate-800"></div>
            </div>
            <div className="relative flex justify-center text-[9px] font-black uppercase tracking-[0.3em]">
              <span className="px-3 bg-white dark:bg-slate-900 text-slate-300 dark:text-slate-600">Auth Bridge</span>
            </div>
          </div>

          <div className="grid grid-cols-3 gap-3">
            <Button 
              variant="secondary" 
              className="px-0 h-11 rounded-xl bg-slate-50 dark:bg-slate-800 border-none hover:bg-slate-100 dark:hover:bg-slate-700"
              onClick={() => window.open('https://google.com', '_blank')}
            >
              <Chrome className="w-4 h-4 text-slate-600 dark:text-slate-400" />
            </Button>
            <Button 
              variant="secondary" 
              className="px-0 h-11 rounded-xl bg-slate-50 dark:bg-slate-800 border-none hover:bg-slate-100 dark:hover:bg-slate-700"
              onClick={() => window.open('https://linkedin.com', '_blank')}
            >
              <Linkedin className="w-4 h-4 text-slate-600 dark:text-slate-400" />
            </Button>
            <Button 
              variant="secondary" 
              className="px-0 h-11 rounded-xl bg-slate-50 dark:bg-slate-800 border-none hover:bg-slate-100 dark:hover:bg-slate-700"
              onClick={() => window.open('https://github.com', '_blank')}
            >
              <Github className="w-4 h-4 text-slate-600 dark:text-slate-400" />
            </Button>
          </div>
        </Card>

        <p className="text-center text-[9px] uppercase font-black text-slate-300 dark:text-slate-600 mt-10 tracking-[0.4em] px-8 leading-loose uppercase">
          Encrypted protocol regulated by Job-Intelligent Privacy Standards
        </p>
      </motion.div>
    </div>
  );
};


