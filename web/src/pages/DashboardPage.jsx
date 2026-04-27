import { useState, useEffect } from 'react';
import { Card, Badge, Button } from '../components/UI';
import { JobCard } from '../components/JobCard';
import { ProfileCard } from '../components/ProfileCard';
import { Search, Bell, Grid, Briefcase, Bookmark, LogOut, Sparkles, User, Sun, Moon, Settings } from 'lucide-react';
import { motion, AnimatePresence } from 'motion/react';
import { cn } from '../lib/utils';
import { useTheme } from '../contexts/ThemeContext';
import { API_BASE_URL } from '../constants';
import { getMatchAnalysis } from '../services/geminiService';

export const DashboardPage = ({ profile, onNavigate, onLogout, onUpdateProfile }) => {
  const [jobs, setJobs] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const { theme, toggleTheme } = useTheme();
  const [savedJobIds, setSavedJobIds] = useState([]);
  const [dashboardQuery, setDashboardQuery] = useState('');

  useEffect(() => {
    console.log("DEBUG: profile updated, triggering fetch...", profile);
    const fetchRecommendations = async () => {
      if (!profile.resumeName && profile.skills.length === 0) {
        setJobs([]);
        setIsLoading(false);
        return;
      }
      setIsLoading(true);
      try {
        const response = await fetch(`${API_BASE_URL}/recommend`, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            skills: profile.skills,
            location: profile.location || "",
            title_preference: profile.role || ""
          })
        });

        let fetchedJobs = [];

        if (response.ok) {
          const data = await response.json();
          if (data.jobs) {
            fetchedJobs = data.jobs.map(j => ({
              id: j.job_id,
              title: j.title,
              company: j.company || 'Unknown',
              location: j.location || 'Remote',
              matchScore: Math.round(j.score * 100),
              skills: j.skills || [],
              postedDate: 'Recently',
              description: j.description || '',
              requirements: j.skills || [],
              url: j.url || null
            }));
          }
        } else if (response.status === 503) {
          console.warn("FAISS index unavailable, initiating Gemini Fallback Protocol...");
          const fallbackResp = await fetch(`${API_BASE_URL}/jobs/?limit=5`);
          const fallbackData = await fallbackResp.json();

          if (Array.isArray(fallbackData)) {
            const scoredPromises = fallbackData.map(async (rawJob) => {
              const jobInput = {
                title: rawJob.title,
                company: rawJob.company?.name || rawJob.company || 'Unknown',
                requirements: rawJob.skills || [],
                description: rawJob.description || ''
              };
              try {
                const analysis = await getMatchAnalysis(jobInput, profile);
                return {
                  id: rawJob.job_id,
                  title: rawJob.title,
                  company: jobInput.company,
                  location: rawJob.location || 'Remote',
                  matchScore: analysis.matchScore || 50,
                  skills: rawJob.skills || [],
                  postedDate: 'Recently',
                  description: rawJob.description || '',
                  requirements: rawJob.skills || [],
                  url: rawJob.url || null,
                  isGeminiMatch: true
                };
              } catch (e) {
                console.error("Gemini failed for job:", rawJob.job_id, e);
                return null;
              }
            });
            const scoredResults = await Promise.all(scoredPromises);
            fetchedJobs = scoredResults.filter(Boolean);
          }
        } else {
          console.error("Failed to fetch recommendations. Status:", response.status);
        }

        setJobs(fetchedJobs);
      } catch (err) {
        console.error("Failed to fetch recommendations:", err);
      } finally {
        setIsLoading(false);
      }
    };

    fetchRecommendations();
  }, [profile]);

  const normalizedDashboardQuery = dashboardQuery.trim().toLowerCase();
  const matchingJobs = normalizedDashboardQuery
    ? jobs.filter((job) => {
        const title = (job.title || '').toLowerCase();
        const company = (job.company || '').toLowerCase();
        const skillsText = Array.isArray(job.skills) ? job.skills.join(' ').toLowerCase() : '';
        return (
          title.includes(normalizedDashboardQuery) ||
          company.includes(normalizedDashboardQuery) ||
          skillsText.includes(normalizedDashboardQuery)
        );
      })
    : jobs;

  const sortedMatches = [...matchingJobs].sort(
    (a, b) => (b.matchScore ?? 0) - (a.matchScore ?? 0)
  );
  const recommendedJobs = normalizedDashboardQuery ? sortedMatches : sortedMatches.slice(0, 3);

  const handleSaveJob = async (job) => {
    if (profile.isGuest) {
      alert("Please sign up to save jobs permanently to your index.");
      return;
    }

    const isSaving = !savedJobIds.includes(job.id);
    const token = localStorage.getItem('access_token');
    
    try {
      const resp = await fetch(`${API_BASE_URL}/jobs/${job.id}/toggle-save`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (resp.ok) {
        setSavedJobIds(prev =>
          prev.includes(job.id) ? prev.filter(id => id !== job.id) : [...prev, job.id]
        );
        if (isSaving) {
          alert(`Job indexed: ${job.title} successfully added to your neural profile.`);
        }
      }
    } catch (e) {
      console.error("Failed to toggle save", e);
    }
  };

  const handleApply = async (job) => {
    if (profile.isGuest) {
      alert("Guest applications are simulated. Sign up to transmit verified credentials.");
      return;
    }

    const token = localStorage.getItem('access_token');
    try {
      const resp = await fetch(`${API_BASE_URL}/jobs/${job.id}/apply`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` }
      });
      if (resp.ok) {
        alert(`Protocol initiated: Application transmitted to ${job.company}. Track progress in the Application section.`);
      }
    } catch (e) {
      console.error("Failed to apply", e);
    }
  };

  const savedJobs = jobs.filter(job => savedJobIds.includes(job.id));
  const [showNotifications, setShowNotifications] = useState(false);
  const [showUserMenu, setShowUserMenu] = useState(false);

  const notifications = [];

  const [selectedApp, setSelectedApp] = useState(null);

  return (
    <div className="h-screen bg-slate-50 dark:bg-slate-950 flex overflow-hidden text-slate-900 dark:text-slate-100 font-sans transition-colors duration-300">
      <AnimatePresence>
        {selectedApp && (
          <div className="fixed inset-0 z-[100] flex items-center justify-center p-4">
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="absolute inset-0 bg-slate-900/60 backdrop-blur-sm"
              onClick={() => setSelectedApp(null)}
            />
            <motion.div
              initial={{ opacity: 0, scale: 0.95, y: 20 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.95, y: 20 }}
              className="relative w-full max-w-sm bg-white dark:bg-slate-900 rounded-3xl shadow-2xl border border-slate-200 dark:border-slate-800 overflow-hidden"
            >
              <div className="p-8">
                <div className="flex justify-between items-start mb-6">
                  <div>
                    <h3 className="text-xl font-black text-slate-900 dark:text-white tracking-tight">{selectedApp.company}</h3>
                    <p className="text-xs font-bold text-blue-600 dark:text-blue-400 mt-1">{selectedApp.role}</p>
                  </div>
                  <div className={cn("px-3 py-1 rounded-lg text-[9px] font-black uppercase tracking-widest text-white shadow-lg", selectedApp.color)}>
                    {selectedApp.status}
                  </div>
                </div>

                <div className="space-y-6">
                  <div className="p-4 bg-slate-50 dark:bg-slate-800/50 rounded-2xl border border-slate-100 dark:border-slate-800">
                    <p className="text-[10px] font-black text-slate-400 uppercase tracking-widest mb-3 leading-none">Operational Status</p>
                    <div className="flex items-center gap-3">
                      <div className="w-10 h-10 bg-blue-100 dark:bg-blue-900/30 rounded-xl flex items-center justify-center">
                        <Sparkles className="w-5 h-5 text-blue-600 dark:text-blue-400" />
                      </div>
                      <div>
                        <p className="text-[11px] font-bold text-slate-700 dark:text-slate-200">Processing Stage</p>
                        <p className="text-[10px] text-slate-500 dark:text-slate-400 font-medium">Next: System Review Session</p>
                      </div>
                    </div>
                  </div>

                  <div className="space-y-2">
                    <div className="flex justify-between items-end">
                      <span className="text-[10px] font-black text-slate-400 uppercase tracking-widest">Protocol Velocity</span>
                      <span className="text-xs font-black text-slate-900 dark:text-white">72% Optimized</span>
                    </div>
                    <div className="h-1.5 w-full bg-slate-100 dark:bg-slate-800 rounded-full overflow-hidden">
                      <div className={cn("h-full rounded-full", selectedApp.color)} style={{ width: '72%' }} />
                    </div>
                  </div>

                  <p className="text-[11px] text-slate-500 dark:text-slate-400 leading-relaxed italic text-center">
                    "This entity is currently reviewing your intelligent index profile. Expected response within 48h."
                  </p>
                </div>

                <div className="mt-8 flex gap-3">
                  <Button variant="secondary" className="flex-1 rounded-2xl h-12 text-[10px] uppercase font-black" onClick={() => setSelectedApp(null)}>Dismiss</Button>
                  <Button className="flex-1 rounded-2xl h-12 text-[10px] uppercase font-black bg-slate-900 text-white" onClick={() => setSelectedApp(null)}>Deep Audit</Button>
                </div>
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
      {/* Sidebar Navigation - Slim Premium Dark Sidebar */}
      <aside className="w-20 flex flex-col items-center py-8 bg-slate-900 dark:bg-slate-900 text-white shrink-0 relative z-50">
        <div className="w-12 h-12 bg-gradient-to-br from-blue-500 to-blue-700 rounded-2xl flex items-center justify-center mb-12 font-black text-2xl shadow-2xl shadow-blue-500/40 cursor-pointer hover:scale-105 transition-transform">
          J
        </div>

        <nav className="flex flex-col gap-8 w-full px-4">
          <button
            onClick={() => onNavigate('dashboard')}
            className={cn(
              "p-3 rounded-2xl transition-all relative group flex items-center justify-center",
              "hover:bg-slate-800",
              "text-blue-400 bg-slate-800 shadow-lg shadow-blue-500/5 dark:shadow-blue-500/10"
            )}
          >
            <Grid className="w-5 h-5" />
            <div className="absolute left-full ml-4 px-3 py-1.5 bg-slate-800 text-white text-[10px] font-black uppercase tracking-widest rounded-lg opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap shadow-xl border border-slate-700 pointer-events-none">
              Overview
            </div>
            <div className="absolute left-0 w-1 h-6 bg-blue-500 rounded-r-full"></div>
          </button>

          <button
            onClick={() => onNavigate('search')}
            className="p-3 rounded-2xl transition-all relative group flex items-center justify-center hover:bg-slate-800 text-slate-500 hover:text-white"
          >
            <Briefcase className="w-5 h-5" />
            <div className="absolute left-full ml-4 px-3 py-1.5 bg-slate-800 text-white text-[10px] font-black uppercase tracking-widest rounded-lg opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap shadow-xl border border-slate-700 pointer-events-none">
              Market
            </div>
          </button>

          {!profile.isGuest && (
            <button
              onClick={() => onNavigate('profile')}
              className="p-3 rounded-2xl transition-all relative group flex items-center justify-center hover:bg-slate-800 text-slate-500 hover:text-white"
            >
              <User className="w-5 h-5" />
              <div className="absolute left-full ml-4 px-3 py-1.5 bg-slate-800 text-white text-[10px] font-black uppercase tracking-widest rounded-lg opacity-0 group-hover:opacity-100 transition-opacity whitespace-nowrap shadow-xl border border-slate-700 pointer-events-none">
                Identity
              </div>
            </button>
          )}
        </nav>

        <div className="mt-auto flex flex-col gap-8 items-center w-full px-4">
          <button
            onClick={toggleTheme}
            className="p-3 rounded-2xl text-slate-500 hover:text-blue-400 hover:bg-blue-400/10 transition-all group relative flex items-center justify-center w-full"
            title={theme === 'light' ? 'Switch to Dark Mode' : 'Switch to Light Mode'}
          >
            {theme === 'light' ? <Moon className="w-5 h-5" /> : <Sun className="w-5 h-5" />}
          </button>
          <button onClick={onLogout} className="p-3 rounded-2xl text-slate-500 hover:text-red-400 hover:bg-red-400/10 transition-all group relative flex items-center justify-center w-full">
            <LogOut className="w-5 h-5" />
          </button>
          {!profile.isGuest && (
            <div className="relative w-full flex justify-center">
              <button
                onClick={() => setShowUserMenu(!showUserMenu)}
                className={cn(
                  "w-10 h-10 rounded-2xl flex items-center justify-center text-[13px] font-black transition-all overflow-hidden group shadow-lg",
                  showUserMenu ? "bg-blue-600 text-white shadow-blue-500/20" : "bg-blue-100 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400 border border-blue-200/50 dark:border-blue-800 hover:scale-105"
                )}
              >
                {profile.name.charAt(0)}
              </button>

              <AnimatePresence>
                {showUserMenu && (
                  <>
                    <motion.div
                      initial={{ opacity: 0 }}
                      animate={{ opacity: 1 }}
                      exit={{ opacity: 0 }}
                      className="fixed inset-0 z-40"
                      onClick={() => setShowUserMenu(false)}
                    />
                    <motion.div
                      initial={{ opacity: 0, scale: 0.9, x: 20 }}
                      animate={{ opacity: 1, scale: 1, x: 0 }}
                      exit={{ opacity: 0, scale: 0.9, x: 20 }}
                      className="absolute bottom-0 left-full ml-4 w-56 bg-white dark:bg-slate-900 rounded-2xl shadow-2xl border border-slate-200 dark:border-slate-800 overflow-hidden z-50 p-2"
                    >
                      <div className="px-4 py-3 border-b border-slate-100 dark:border-slate-800 mb-2">
                        <p className="text-[10px] font-black text-slate-400 uppercase tracking-widest leading-tight">Identity Node</p>
                        <p className="text-sm font-bold text-slate-900 dark:text-white truncate">{profile.name}</p>
                      </div>
                      <button
                        onClick={() => { onNavigate('profile'); setShowUserMenu(false); }}
                        className="w-full flex items-center gap-3 px-4 py-2.5 text-[11px] font-bold text-slate-600 dark:text-slate-400 hover:bg-blue-50 dark:hover:bg-blue-900/20 hover:text-blue-600 dark:hover:text-blue-400 rounded-xl transition-colors"
                      >
                        <User className="w-4 h-4" />
                        View Profile
                      </button>
                      <button
                        onClick={() => { onNavigate('profile'); setShowUserMenu(false); }}
                        className="w-full flex items-center gap-3 px-4 py-2.5 text-[11px] font-bold text-slate-600 dark:text-slate-400 hover:bg-blue-50 dark:hover:bg-blue-900/20 hover:text-blue-600 dark:hover:text-blue-400 rounded-xl transition-colors"
                      >
                        <Settings className="w-4 h-4" />
                        Protocol Settings
                      </button>
                      <div className="h-px bg-slate-100 dark:bg-slate-800 my-2 mx-2"></div>
                      <button
                        onClick={onLogout}
                        className="w-full flex items-center gap-3 px-4 py-2.5 text-[11px] font-bold text-red-500 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-xl transition-colors"
                      >
                        <LogOut className="w-4 h-4" />
                        De-authenticate
                      </button>
                    </motion.div>
                  </>
                )}
              </AnimatePresence>
            </div>
          )}
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="flex-1 flex flex-col min-w-0">
        {/* Header Bar - Glassmorphism */}
        <header className="h-16 bg-white/70 dark:bg-slate-900/70 backdrop-blur-md border-b border-slate-200/50 dark:border-slate-800 flex items-center justify-between px-8 shrink-0 z-40 sticky top-0">
          <div className="flex items-center bg-slate-200/50 dark:bg-slate-800/50 border border-slate-200/50 dark:border-slate-800 rounded-xl px-4 py-2 w-full max-w-sm group focus-within:bg-white dark:focus-within:bg-slate-800 focus-within:shadow-md focus-within:border-blue-400 transition-all">
            <Search className="w-4 h-4 text-slate-400 mr-2 group-focus-within:text-blue-500" />
            <input
              type="text"
              placeholder="Search intelligent index..."
              className="bg-transparent border-none text-xs font-bold w-full focus:ring-0 outline-none placeholder:text-slate-400 dark:text-white"
              value={dashboardQuery}
              onChange={(e) => setDashboardQuery(e.target.value)}
            />
          </div>
          <div className="flex items-center gap-6">
            {!profile.isGuest && (
              <div className="relative">
                <button
                  onClick={() => setShowNotifications(!showNotifications)}
                  className={cn(
                    "relative group p-2 rounded-xl transition-all",
                    showNotifications ? "bg-blue-600 text-white" : "bg-slate-100 dark:bg-slate-800 text-slate-500 dark:text-slate-400 hover:bg-slate-200 dark:hover:bg-slate-700"
                  )}
                >
                  <Bell className="w-4 h-4" />
                  <span className={cn(
                    "absolute top-0 right-0 w-2 h-2 bg-blue-600 border-2 border-white dark:border-slate-900 rounded-full",
                    showNotifications && "hidden"
                  )}></span>
                </button>

                <AnimatePresence>
                  {showNotifications && (
                    <>
                      <motion.div
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        exit={{ opacity: 0 }}
                        className="fixed inset-0 z-40"
                        onClick={() => setShowNotifications(false)}
                      />
                      <motion.div
                        initial={{ opacity: 0, y: 10, scale: 0.95 }}
                        animate={{ opacity: 1, y: 0, scale: 1 }}
                        exit={{ opacity: 0, y: 10, scale: 0.95 }}
                        className="absolute right-0 mt-3 w-80 bg-white dark:bg-slate-900 rounded-2xl shadow-2xl border border-slate-200 dark:border-slate-800 overflow-hidden z-50 mt-12"
                      >
                        <div className="p-4 border-b border-slate-100 dark:border-slate-800 flex justify-between items-center bg-slate-50/50 dark:bg-slate-800/30">
                          <h3 className="text-xs font-black text-slate-900 dark:text-white uppercase tracking-widest">Protocol Intelligence</h3>
                          <span className="text-[9px] font-bold text-blue-600 uppercase">{notifications.filter(n => n.unread).length} New</span>
                        </div>
                        <div className="max-h-[350px] overflow-y-auto">
                          {notifications.map((n) => (
                            <div
                              key={n.id}
                              className={cn(
                                "p-4 border-b border-slate-50 dark:border-slate-800/50 hover:bg-slate-50 dark:hover:bg-slate-800/50 transition-colors cursor-pointer group",
                                n.unread && "bg-blue-50/20 dark:bg-blue-900/10"
                              )}
                            >
                              <div className="flex justify-between items-start mb-1">
                                <h4 className="text-[11px] font-black text-slate-900 dark:text-white uppercase tracking-tight">{n.title}</h4>
                                <span className="text-[9px] text-slate-400 font-medium">{n.time}</span>
                              </div>
                              <p className="text-[10px] text-slate-500 dark:text-slate-400 leading-relaxed">{n.message}</p>
                              {n.unread && (
                                <div className="mt-2 flex items-center gap-1.5 font-black text-[8px] text-blue-600 uppercase tracking-widest">
                                  <span className="w-1 h-1 bg-blue-600 rounded-full animate-pulse"></span>
                                  New Intelligence
                                </div>
                              )}
                            </div>
                          ))}
                        </div>
                        <button className="w-full py-3 text-[10px] font-black text-slate-400 uppercase tracking-widest hover:text-blue-600 dark:hover:text-blue-400 bg-slate-50/50 dark:bg-slate-800/30 transition-colors">
                          Clear Audit Log
                        </button>
                      </motion.div>
                    </>
                  )}
                </AnimatePresence>
              </div>
            )}
            <Button size="sm" onClick={() => onNavigate('search')}>Optimize Search</Button>
          </div>
        </header>

        {/* Dashboard Viewport - 12 Column Grid */}
        <div className="flex-1 p-6 grid grid-cols-12 gap-6 overflow-hidden bg-slate-50/50 dark:bg-slate-950/50">

          {/* Column 1: Profile (3/12) */}
          <section className="col-span-3 flex flex-col gap-6 overflow-y-auto pr-1">
            <ProfileCard
              profile={profile}
              onUpdateProfile={onUpdateProfile}
              onViewProfile={() => onNavigate('profile')}
            />
          </section>

          {/* Column 2: Recommended Jobs (6/12) */}
          <section className="col-span-6 flex flex-col gap-4 overflow-y-auto px-1 scrollbar-hide">
            <div className="flex items-center justify-between shrink-0 mb-2">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-blue-600 rounded-xl shadow-lg shadow-blue-500/20">
                  <Sparkles className="w-4 h-4 text-white" />
                </div>
                <div>
                  <h2 className="text-lg font-black text-slate-800 dark:text-white tracking-tight leading-none mb-1">AI Curated Picks</h2>
                  <p className="text-[10px] text-slate-400 font-bold uppercase tracking-widest">Based on your indexed trajectory</p>
                </div>
              </div>
              <div className="flex gap-2">
                <select className="text-[10px] font-black uppercase tracking-widest border-slate-200 dark:border-slate-800 rounded-xl bg-white dark:bg-slate-900 text-slate-900 dark:text-slate-100 py-2 pl-3 pr-8 focus:ring-0 cursor-pointer shadow-sm hover:border-slate-300 dark:hover:border-slate-700">
                  <option>Best Match</option>
                  <option>Relativity</option>
                  <option>Salary Range</option>
                </select>
              </div>
            </div>

            <div className="flex flex-col gap-3">
              {isLoading ? (
                Array(3).fill(0).map((_, i) => (
                  <div key={i} className="h-32 bg-slate-100 dark:bg-slate-800 animate-pulse rounded-3xl" />
                ))
              ) : (
                <>
                  {recommendedJobs.map(job => (
                    <JobCard key={job.id} job={{ ...job, profile }} onSave={handleSaveJob} onApply={handleApply} />
                  ))}
                  {recommendedJobs.length === 0 && (
                    <div className="py-20 text-center border-2 border-dashed border-slate-100 dark:border-slate-800 rounded-[2.5rem] bg-slate-50/30 dark:bg-slate-900/10">
                      <p className="text-[10px] font-black text-slate-300 dark:text-slate-700 uppercase tracking-[0.3em]">No relativity matches detected in current index segment.</p>
                    </div>
                  )}
                </>
              )}
            </div>

            <Button variant="secondary" size="md" className="w-full mt-4 text-slate-500 dark:text-slate-400 font-black border-slate-100 dark:border-slate-800 bg-slate-100/50 dark:bg-slate-800/50 hover:bg-slate-100 dark:hover:bg-slate-800" onClick={() => onNavigate('search')}>
              Analyze all {jobs.length} matches
            </Button>
          </section>

          {/* Column 3: Status & Saved (3/12) */}
          <section className="col-span-3 flex flex-col gap-6 overflow-y-auto pl-1">
            <div className="bg-slate-900 rounded-2xl p-6 text-white shadow-2xl shadow-slate-900/10 border border-slate-800 relative overflow-hidden group">
              <div className="absolute top-0 right-0 w-32 h-32 bg-blue-600/10 blur-3xl -mr-16 -mt-16 group-hover:bg-blue-600/20 transition-all duration-700"></div>
              <div className="flex items-center gap-3 mb-4 relative z-10">
                <div className="p-2 bg-blue-600 rounded-xl shrink-0">
                  <Sparkles className="w-4 h-4 text-white" />
                </div>
                <h3 className="font-bold text-sm tracking-tight">AI Matching Status</h3>
              </div>
              <div className="flex items-center justify-between mb-4 border-b border-white/10 pb-3 relative z-10">
                <span className="text-[10px] text-slate-400 uppercase tracking-widest font-black">Sync Accuracy</span>
                <span className="bg-blue-600 px-2.5 py-0.5 rounded-lg text-[9px] font-black uppercase tracking-widest">Optimal</span>
              </div>
              <div className="mb-6 relative z-10">
                <p className="text-xs text-slate-300 leading-relaxed font-medium">
                  {profile.resumeName
                    ? `Active Index: ${profile.resumeName}`
                    : "No resume source detected in active index."}
                </p>
              </div>
              <Button
                variant="glass"
                size="sm"
                className="w-full font-black h-10 text-[10px] tracking-[0.1em] relative z-10"
                onClick={() => document.getElementById('profile-resume-upload')?.click()}
              >
                {profile.resumeName ? 'Refresh Source' : 'Upload Source'}
              </Button>
            </div>

          </section>
        </div>
      </main>
    </div>
  );
};
