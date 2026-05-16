import { useState } from 'react';
import { Button, Card } from '../components/UI';
import { Upload, Mail, Lock, FileText, ArrowRight, Loader2 } from 'lucide-react';
import { motion } from 'motion/react';
import { cn } from '../lib/utils';
import { API_BASE_URL } from '../constants';

export const AuthPage = ({ onAuth }) => {
  const [isLoginMode, setIsLoginMode] = useState(true);
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleGuestUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setIsUploading(true);
    setUploadProgress(20);

    setTimeout(() => setUploadProgress(60), 1000);

    try {
      const form = new FormData();
      form.append('file', file);

      const response = await fetch(`${API_BASE_URL}/resume/parse`, {
        method: 'POST',
        body: form
      });

      if (!response.ok) {
        const detail = await response.text();
        throw new Error(detail || 'Resume parse failed');
      }

      setUploadProgress(100);
      const parsed = await response.json();
      const fallbackName = file.name.replace(/\.[^.]+$/, '').replace(/[._-]+/g, ' ') || 'Guest User';
      const normalizedRole = parsed?.title_preference || 'Professional Profile';

      onAuth({
        name: fallbackName,
        role: normalizedRole,
        skills: parsed?.skills?.length ? parsed.skills : [],
        experience: 'Profile from resume',
        completeness: 85,
        bio: 'Parsed from uploaded resume as a Guest. Sign up to save this profile permanently.',
        resumeName: file.name,
        location: parsed?.location || '',
        isGuest: true
      });
    } catch (err) {
      console.error('Resume parse failed:', err);
      onAuth({
        name: 'Guest User',
        resumeName: file.name,
        completeness: 10,
        isGuest: true
      });
    } finally {
      setIsUploading(false);
    }
  };

  const handleAuthSubmit = async (e) => {
    e.preventDefault();
    setError('');

    if (!email || !password) {
      setError('Identity UID and Secure Key are required.');
      return;
    }

    setIsLoading(true);
    try {
      const endpoint = isLoginMode ? '/auth/login' : '/auth/signup';
      const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email, password })
      });

      if (!response.ok) {
        const errData = await response.json().catch(() => null);
        let errorMessage = 'Authentication failed. Incorrect signature.';
        if (errData?.detail) {
          if (Array.isArray(errData.detail)) {
            errorMessage = errData.detail[0].msg;
          } else if (typeof errData.detail === 'string') {
            errorMessage = errData.detail;
          }
        }
        throw new Error(errorMessage);
      }

      const data = await response.json();

      if (isLoginMode) {
        localStorage.setItem('access_token', data.access_token);
        
        let profileData = null;
        try {
          const profileRes = await fetch(`${API_BASE_URL}/profile/`, {
            headers: { 'Authorization': `Bearer ${data.access_token}` }
          });
          if (profileRes.ok) {
            profileData = await profileRes.json();
          }
        } catch (e) {
          console.error("DEBUG: Failed to fetch profile after login", e);
        }

        onAuth({
          name: profileData?.full_name || email.split('@')[0],
          email: profileData?.email_contact || email,
          role: profileData?.role || '',
          bio: profileData?.bio || '',
          location: profileData?.base_location || '',
          timeline: profileData?.timeline_entries || [],
          education: profileData?.education_entries || [],
          completeness: profileData ? 50 : 5,
          isGuest: false
        });
      } else {
        setIsLoginMode(true);
        setError('Protocol Initialized: Identity created. Please authenticate to gain access.');
        setPassword('');
      }
    } catch (err) {
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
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
              onClick={() => setIsLoginMode(false)}
              className={cn(
                "flex-1 py-2 text-[10px] font-black uppercase tracking-widest rounded-lg transition-all",
                !isLoginMode ? "bg-white dark:bg-slate-700 text-blue-600 dark:text-blue-400 shadow-sm" : "text-slate-400 hover:text-slate-600 font-bold"
              )}
            >
              Sign Up
            </button>
            <button
              onClick={() => setIsLoginMode(true)}
              className={cn(
                "flex-1 py-2 text-[10px] font-black uppercase tracking-widest rounded-lg transition-all",
                isLoginMode ? "bg-white dark:bg-slate-700 text-blue-600 dark:text-blue-400 shadow-sm" : "text-slate-400 hover:text-slate-600 font-bold"
              )}
            >
              Login
            </button>
          </div>

          <form className="space-y-5" onSubmit={handleAuthSubmit}>
            {error && (
              <div className="p-3 bg-red-50 dark:bg-red-900/20 border border-red-200 dark:border-red-800 rounded-xl text-[10px] uppercase font-black text-red-600 dark:text-red-400 tracking-widest text-center">
                {error}
              </div>
            )}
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
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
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
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                />
              </div>
            </div>

            <Button type="submit" disabled={isLoading} className="w-full mt-4 h-12 rounded-xl group">
              {isLoading ? (
                <Loader2 className="w-4 h-4 animate-spin mix-blend-difference" />
              ) : (
                <>
                  {isLoginMode ? 'Grant Index Access' : 'Create Intelligence Profile'}
                  <ArrowRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
                </>
              )}
            </Button>
          </form>

          <div className="mt-8 relative">
            <div className="absolute inset-0 flex items-center">
              <div className="w-full border-t border-slate-200 dark:border-slate-800"></div>
            </div>
            <div className="relative flex justify-center text-[9px] uppercase font-black tracking-widest">
              <span className="bg-white dark:bg-slate-950 px-4 text-slate-400">Or continue as guest</span>
            </div>
          </div>

          <div className="mt-6">
            <div className="border-2 border-dashed border-slate-200 dark:border-slate-800 rounded-2xl p-6 bg-slate-50/50 dark:bg-slate-900/50 hover:bg-white dark:hover:bg-slate-800 hover:border-blue-400/50 hover:shadow-xl hover:shadow-blue-500/5 transition-all cursor-pointer relative group text-center overflow-hidden">
              <input
                type="file"
                className="absolute inset-0 opacity-0 cursor-pointer z-20"
                onChange={handleGuestUpload}
                disabled={isUploading}
                accept=".pdf,.doc,.docx"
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
                <div className="flex items-center justify-center gap-4 relative z-10">
                  <div className="w-12 h-12 bg-white dark:bg-slate-800 rounded-2xl flex items-center justify-center shrink-0 shadow-md group-hover:scale-110 transition-transform duration-500">
                    <FileText className="w-5 h-5 text-slate-400 dark:text-slate-500 group-hover:text-blue-600 transition-colors" />
                  </div>
                  <div className="text-left">
                    <p className="text-[11px] font-black text-slate-700 dark:text-slate-300 uppercase tracking-widest">Fast-Track Upload</p>
                    <p className="text-[9px] text-slate-400 mt-1 uppercase font-bold tracking-tighter leading-none">Drop resume • No sign up</p>
                  </div>
                </div>
              )}
            </div>
          </div>


        </Card>

        <p className="text-center text-[9px] uppercase font-black text-slate-300 dark:text-slate-600 mt-10 tracking-[0.4em] px-8 leading-loose">
          Encrypted protocol regulated by Job-Intelligent Privacy Standards
        </p>
      </motion.div>
    </div>
  );
};
