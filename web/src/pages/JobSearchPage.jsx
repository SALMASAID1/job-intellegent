import { useState, useEffect } from 'react';
import { API_BASE_URL } from '../constants';
import { getMatchAnalysis } from '../services/geminiService';
import { JobCard } from '../components/JobCard';
import { Button, Card } from '../components/UI';
import { Search, Filter, ArrowLeft, ChevronDown, Sun, Moon, X, Briefcase, DollarSign, User, LogOut, Settings, Loader2, CheckCircle2 } from 'lucide-react';
import { useTheme } from '../contexts/ThemeContext';
import { motion, AnimatePresence } from 'motion/react';
import { cn } from '../lib/utils';

export const JobSearchPage = ({ profile, onNavigate, onLogout, onBack }) => {
  const { theme, toggleTheme } = useTheme();
  const [searchQuery, setSearchQuery] = useState('');
  const [jobs, setJobs] = useState([]);
  const [isLoading, setIsLoading] = useState(true);
  const [activeCategory, setActiveCategory] = useState('All');
  const [showParameters, setShowParameters] = useState(false);
  const [showUserMenu, setShowUserMenu] = useState(false);
  const [isApplying, setIsApplying] = useState(null);
  const [currentPage, setCurrentPage] = useState(1);
  const jobsPerPage = 9;

  // Filter states
  const [location, setLocation] = useState('All');
  const [jobType, setJobType] = useState('All');
  const [salaryRange, setSalaryRange] = useState('All');

  const categories = ['All', 'Engineering', 'Design', 'Data', 'Product', 'Marketing'];
  const locations = ['All', 'Remote', 'San Francisco', 'New York', 'London', 'Berlin'];
  const jobTypes = ['All', 'Full-time', 'Contract', 'Part-time'];

    const inferCategory = (title, skills) => {
      const t = (title || "").toLowerCase().trim();
      const s = (skills || []).join(" ").toLowerCase();
      
      // Design
      if (t.includes('design') || t.includes('ux') || t.includes('ui') || t.includes('creative') || t.includes('graphic') || s.includes('figma') || s.includes('adobe') || s.includes('canva')) 
        return 'Design';
      
      // Data
      if (t.includes('data') || t.includes('analyt') || t.includes('scientist') || t.includes('statistic') || s.includes('python') || s.includes('sql') || s.includes('machine learning') || s.includes('ai') || s.includes('tableau')) 
        return 'Data';
      
      // Product
      if (t.includes('product') || t.includes('manager') || t.includes('owner') || t.includes('po ') || t.includes('agile') || t.includes('scrum')) 
        return 'Product';
      
      // Marketing
      if (t.includes('marketing') || t.includes('sales') || t.includes('growth') || t.includes('seo') || t.includes('content') || t.includes('social media') || t.includes('brand')) 
        return 'Marketing';
      
      // Engineering (Explicit check)
      if (t.includes('engineer') || t.includes('developer') ||t.includes('senior') ||t.includes('junior') || t.includes('staff') || t.includes('tech') || t.includes('architect') || t.includes('build') || t.includes('leader') || s.includes('javascript') || s.includes('java') || s.includes('react'))
        return 'Engineering';

      // Default fallback
      return 'Engineering';
    };

  const [sortBy, setSortBy] = useState('RELEVANCE INDEX');
  const [showSortMenu, setShowSortMenu] = useState(false);

  useEffect(() => {
    const fetchJobs = async () => {
      setIsLoading(true);
      try {
        const trimmedQuery = searchQuery.trim();
        const isDbSearch = Boolean(trimmedQuery);
        const endpoint = isDbSearch
          ? `${API_BASE_URL}/jobs/search?limit=100`
          : `${API_BASE_URL}/recommend`;

        const response = await fetch(endpoint, {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            skills: profile.skills,
            location: profile.location || "",
            title_preference: isDbSearch ? trimmedQuery : (profile.role || "")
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
              type: 'Full-time',
              category: inferCategory(j.title, j.skills),
              description: j.description || '',
              url: j.url || null,
              requirements: j.skills || []
            }));
          }
        } else if (!isDbSearch && response.status === 503) {
          console.warn("FAISS index unavailable, initiating Gemini Fallback Protocol...");
          const fallbackResp = await fetch(`${API_BASE_URL}/jobs/?limit=20${searchQuery ? `&skill=${encodeURIComponent(searchQuery)}` : ''}`);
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
                  type: 'Full-time',
                  category: inferCategory(rawJob.title, rawJob.skills),
                  description: rawJob.description || '',
                  url: rawJob.url || null,
                  requirements: rawJob.skills || [],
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
        }

        setJobs(fetchedJobs);
        setCurrentPage(1); // Reset pagination on new search
      } catch (err) {
        console.error("Search fetch failed:", err);
      } finally {
        setIsLoading(false);
      }
    };
    fetchJobs();
  }, [searchQuery, profile]);

  const handleApply = (job) => {
    setIsApplying(job.id);
    setTimeout(() => {
      setIsApplying(null);
      alert(`Protocol initiated: Application transmitted to ${job.company}. Check Audit Log for status updates.`);
    }, 1500);
  };
  const filteredJobs = jobs.filter(job => {
    // Normalization for robust comparison
    const matchesCategory = activeCategory === 'All' || 
                           (job.category || '').toLowerCase() === activeCategory.toLowerCase();
    const matchesLocation = location === 'All' || job.location.includes(location) || (location === 'Remote' && job.location.toLowerCase().includes('remote'));
    const matchesType = jobType === 'All' || job.type === jobType;

    return matchesCategory && matchesLocation && matchesType;
  });

  // Sort and Paginate
  const sortedJobs = [...filteredJobs].sort((a, b) => {
    if (sortBy === 'RELEVANCE INDEX') return (b.matchScore || 0) - (a.matchScore || 0);
    return 0;
  });

  const indexOfLastJob = currentPage * jobsPerPage;
  const indexOfFirstJob = indexOfLastJob - jobsPerPage;
  const currentJobs = sortedJobs.slice(indexOfFirstJob, indexOfLastJob);
  const totalPages = Math.ceil(sortedJobs.length / jobsPerPage);

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 font-sans text-slate-900 dark:text-slate-100 overflow-x-hidden transition-colors duration-300 relative">
      <header className="bg-white/70 dark:bg-slate-900/70 backdrop-blur-md border-b border-slate-200/50 dark:border-slate-800 sticky top-0 z-40 h-16 flex items-center px-6">
        <div className="max-w-7xl mx-auto w-full flex items-center justify-between">
          <button onClick={onBack} className="flex items-center gap-2 text-slate-400 hover:text-blue-600 transition-colors text-[10px] font-black uppercase tracking-widest group">
            <div className="p-1.5 bg-slate-100 dark:bg-slate-800 rounded-lg group-hover:bg-blue-600 group-hover:text-white transition-colors">
              <ArrowLeft className="w-3.5 h-3.5" />
            </div>
            Protocol Index
          </button>

          <div className="flex-1 max-w-xl mx-8 px-4 h-11 bg-slate-200/50 dark:bg-slate-800/50 border border-slate-200/50 dark:border-slate-800 rounded-xl flex items-center group focus-within:bg-white dark:focus-within:bg-slate-800 focus-within:shadow-lg focus-within:border-blue-400 transition-all">
            <Search className="w-4 h-4 text-slate-400 mr-2 group-focus-within:text-blue-500" />
            <input
              type="text"
              placeholder="Search intelligent index for roles, stacks, or entities..."
              className="w-full bg-transparent border-none focus:ring-0 outline-none text-xs font-bold placeholder:text-slate-400 dark:text-white"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
          </div>

          <div className="flex items-center gap-4">
            <button
              onClick={toggleTheme}
              className="p-2.5 rounded-xl text-slate-400 hover:text-blue-600 hover:bg-blue-50 dark:hover:bg-blue-900/20 transition-all"
            >
              {theme === 'light' ? <Moon className="w-4 h-4" /> : <Sun className="w-4 h-4" />}
            </button>
            <Button
              variant="secondary"
              size="md"
              className="hidden sm:flex border-slate-200 dark:border-slate-700 h-11 px-6 rounded-xl hover:shadow-md"
              onClick={() => setShowParameters(true)}
            >
              <Filter className="w-3.5 h-3.5" />
              Parameters
            </Button>
            <div className="relative">
              <button
                onClick={() => setShowUserMenu(!showUserMenu)}
                className={cn(
                  "w-10 h-10 rounded-xl flex items-center justify-center text-[13px] font-black transition-all overflow-hidden group shadow-lg",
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
                      initial={{ opacity: 0, scale: 0.9, y: 10 }}
                      animate={{ opacity: 1, scale: 1, y: 0 }}
                      exit={{ opacity: 0, scale: 0.9, y: 10 }}
                      className="absolute right-0 mt-3 w-56 bg-white dark:bg-slate-900 rounded-2xl shadow-2xl border border-slate-200 dark:border-slate-800 overflow-hidden z-50 p-2"
                    >
                      <div className="px-4 py-3 border-b border-slate-100 dark:border-slate-800 mb-2">
                        <p className="text-[10px] font-black text-slate-400 uppercase tracking-widest leading-tight">Identity Node</p>
                        <p className="text-sm font-bold text-slate-900 dark:text-white truncate uppercase">{profile.name}</p>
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
          </div>
        </div>
      </header>

      {/* Slide-over Parameters Panel */}
      <AnimatePresence>
        {showParameters && (
          <>
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={() => setShowParameters(false)}
              className="fixed inset-0 bg-slate-900/40 backdrop-blur-sm z-50"
            />
            <motion.div
              initial={{ x: '100%' }}
              animate={{ x: 0 }}
              exit={{ x: '100%' }}
              transition={{ type: 'spring', damping: 25, stiffness: 200 }}
              className="fixed right-0 top-0 bottom-0 w-full max-w-xs bg-white dark:bg-slate-900 shadow-2xl z-50 p-8 border-l border-slate-200 dark:border-slate-800"
            >
              <div className="flex justify-between items-center mb-8">
                <div className="flex items-center gap-2">
                  <div className="p-2 bg-blue-100 dark:bg-blue-900/30 rounded-xl">
                    <Filter className="w-4 h-4 text-blue-600 dark:text-blue-400" />
                  </div>
                  <h3 className="text-sm font-black text-slate-900 dark:text-white uppercase tracking-widest">Parameters</h3>
                </div>
                <button
                  onClick={() => setShowParameters(false)}
                  className="p-2 hover:bg-slate-100 dark:hover:bg-slate-800 rounded-full transition-colors"
                >
                  <X className="w-4 h-4 text-slate-400" />
                </button>
              </div>

              <div className="space-y-8">
                {/* Location Filter */}
                <div className="space-y-3">
                  <div className="flex items-center gap-2">
                    <label className="text-[10px] font-black text-slate-400 uppercase tracking-widest">Geographical Node</label>
                  </div>
                  <div className="grid grid-cols-2 gap-2">
                    {locations.map(loc => (
                      <button
                        key={loc}
                        onClick={() => setLocation(loc)}
                        className={`text-[10px] font-bold px-3 py-2 rounded-xl transition-all border ${location === loc
                          ? 'bg-blue-600 border-blue-600 text-white shadow-lg shadow-blue-500/20'
                          : 'bg-slate-50 dark:bg-slate-800 border-slate-100 dark:border-slate-800 text-slate-500 dark:text-slate-400 hover:border-blue-300'
                          }`}
                      >
                        {loc}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Job Type Filter */}
                <div className="space-y-3">
                  <div className="flex items-center gap-2">
                    <Briefcase className="w-3.5 h-3.5 text-slate-400" />
                    <label className="text-[10px] font-black text-slate-400 uppercase tracking-widest">Internal Protocol</label>
                  </div>
                  <div className="flex flex-wrap gap-2">
                    {jobTypes.map(type => (
                      <button
                        key={type}
                        onClick={() => setJobType(type)}
                        className={`text-[10px] font-bold px-4 py-2 rounded-xl transition-all border ${jobType === type
                          ? 'bg-blue-600 border-blue-600 text-white shadow-lg shadow-blue-500/20'
                          : 'bg-slate-50 dark:bg-slate-800 border-slate-100 dark:border-slate-800 text-slate-500 dark:text-slate-400 hover:border-blue-300'
                          }`}
                      >
                        {type}
                      </button>
                    ))}
                  </div>
                </div>

                {/* Salary Range */}
                <div className="space-y-3">
                  <div className="flex items-center gap-2">
                    <DollarSign className="w-3.5 h-3.5 text-slate-400" />
                    <label className="text-[10px] font-black text-slate-400 uppercase tracking-widest">Resource Allocation</label>
                  </div>
                  <select
                    value={salaryRange}
                    onChange={(e) => setSalaryRange(e.target.value)}
                    className="w-full bg-slate-50 dark:bg-slate-800 border-slate-100 dark:border-slate-800 rounded-xl py-3 px-4 text-xs font-bold text-slate-900 dark:text-white focus:ring-0 outline-none"
                  >
                    <option value="All">All Ranges</option>
                    <option value="100k+">$100k - $150k</option>
                    <option value="150k+">$150k - $200k</option>
                    <option value="200k+">$200k+</option>
                  </select>
                </div>
              </div>

              <div className="absolute bottom-10 left-8 right-8">
                <Button
                  className="w-full h-12"
                  onClick={() => {
                    setLocation('All');
                    setJobType('All');
                    setSalaryRange('All');
                  }}
                >
                  Reset Logic
                </Button>
              </div>
            </motion.div>
          </>
        )}
      </AnimatePresence>

      <main className="max-w-7xl mx-auto px-6 py-10">
        <section className="mb-12">
          <div className="flex items-center gap-3 overflow-x-auto pb-4 scrollbar-hide">
            {categories.map(cat => (
              <button
                key={cat}
                onClick={() => { setActiveCategory(cat); setCurrentPage(1); }}
                className={`whitespace-nowrap px-6 py-2 rounded-xl border text-[10px] font-black uppercase tracking-widest transition-all ${activeCategory === cat
                  ? 'bg-slate-900 dark:bg-white dark:text-slate-900 border-slate-900 dark:border-white text-white shadow-xl shadow-slate-900/10'
                  : 'bg-white dark:bg-slate-900 border-slate-200/60 dark:border-slate-800 text-slate-400 hover:border-blue-300 hover:text-blue-600 dark:hover:text-blue-400 hover:shadow-md'
                  }`}
              >
                {cat}
              </button>
            ))}
          </div>
        </section>

        <div className="flex justify-between items-center mb-8 px-2 border-b border-slate-200/50 dark:border-slate-800 pb-4">
          <div className="flex items-center gap-3">
            <div className="w-1.5 h-1.5 bg-blue-600 rounded-full animate-pulse"></div>
            <span className="text-[10px] font-black uppercase tracking-[0.3em] text-slate-400">Index Snapshot</span>
            <span className="bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-400 text-[10px] font-black px-2.5 py-1 rounded-lg border border-blue-200 dark:border-blue-800">{filteredJobs.length} Entities FOUND</span>
          </div>
          <div className="relative">
            <div
              onClick={() => setShowSortMenu(!showSortMenu)}
              className="flex items-center gap-2 text-[10px] font-black uppercase tracking-[0.2em] text-slate-400 cursor-pointer hover:text-slate-900 dark:hover:text-slate-100 transition-all group"
            >
              Order By: <span className="text-blue-600 dark:text-blue-400 group-hover:underline underline-offset-4">{sortBy}</span>
              <ChevronDown className={cn("w-3.5 h-3.5 transition-transform", showSortMenu && "rotate-180")} />
            </div>

            <AnimatePresence>
              {showSortMenu && (
                <>
                  <div className="fixed inset-0 z-10" onClick={() => setShowSortMenu(false)} />
                  <motion.div
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: 10 }}
                    className="absolute right-0 mt-2 w-48 bg-white dark:bg-slate-900 rounded-xl shadow-xl border border-slate-200 dark:border-slate-800 z-20 overflow-hidden"
                  >
                    {['RELEVANCE INDEX', 'RELATIVITY', 'SALARY MAGNITUDE', 'CHRONOLOGY'].map(option => (
                      <button
                        key={option}
                        onClick={() => { setSortBy(option); setShowSortMenu(false); }}
                        className="w-full text-left px-4 py-2.5 text-[10px] font-black uppercase tracking-widest hover:bg-blue-50 dark:hover:bg-blue-900/20 hover:text-blue-600 transition-colors"
                      >
                        {option}
                      </button>
                    ))}
                  </motion.div>
                </>
              )}
            </AnimatePresence>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 relative">
          <AnimatePresence>
            {isApplying && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                exit={{ opacity: 0 }}
                className="fixed inset-0 z-[60] flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-md"
              >
                <div className="bg-white dark:bg-slate-900 p-8 rounded-3xl shadow-2xl border border-slate-200 dark:border-slate-800 max-w-sm w-full text-center">
                  <Loader2 className="w-12 h-12 text-blue-600 animate-spin mx-auto mb-4" />
                  <h3 className="text-sm font-black text-slate-900 dark:text-white uppercase tracking-[0.2em] mb-2">Transmitting Application</h3>
                  <p className="text-[10px] text-slate-400 font-bold uppercase tracking-widest mb-6 leading-relaxed">Securing data packet and establishing peer-to-peer uplink...</p>
                </div>
              </motion.div>
            )}
          </AnimatePresence>

          {currentJobs.length > 0 ? (
            currentJobs.map(job => (
              <JobCard key={job.id} job={{ ...job, profile }} onSave={() => { }} onApply={handleApply} />
            ))
          ) : (
            <div className="col-span-full py-24 bg-white dark:bg-slate-900 rounded-3xl border border-dashed border-slate-200 dark:border-slate-800 flex flex-col items-center">
              <div className="p-5 bg-slate-50 dark:bg-slate-800 rounded-2xl mb-4 text-slate-200 dark:text-slate-700">
                <Search className="w-12 h-12" />
              </div>
              <h3 className="text-sm font-black text-slate-900 dark:text-white uppercase tracking-[0.3em] mb-2">Protocol Mismatch</h3>
              <p className="text-[11px] text-slate-400 font-bold uppercase tracking-widest">Adjust search parameters in the protocol index.</p>
              <Button
                variant="outline"
                className="mt-10 text-[10px] font-black px-10 h-11 border-slate-200 dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-800"
                onClick={() => { setSearchQuery(''); setActiveCategory('All'); }}
              >
                Reset Matrix Filters
              </Button>
            </div>
          )}
        </div>

        {/* Pagination Controls */}
        {totalPages > 1 && (
          <div className="mt-12 flex justify-center items-center gap-4">
            <Button 
              variant="secondary" 
              size="sm" 
              disabled={currentPage === 1}
              onClick={() => { setCurrentPage(prev => Math.max(prev - 1, 1)); window.scrollTo({ top: 0, behavior: 'smooth' }); }}
              className="rounded-xl px-4 py-2 text-[10px] uppercase font-black tracking-widest disabled:opacity-20"
            >
              Previous Segment
            </Button>
            <div className="flex gap-2">
              {Array.from({ length: Math.min(5, totalPages) }, (_, i) => {
                 let pageNum;
                 if (totalPages <= 5) pageNum = i + 1;
                 else if (currentPage <= 3) pageNum = i + 1;
                 else if (currentPage >= totalPages - 2) pageNum = totalPages - 4 + i;
                 else pageNum = currentPage - 2 + i;
                 
                 return (
                   <button
                     key={pageNum}
                     onClick={() => { setCurrentPage(pageNum); window.scrollTo({ top: 0, behavior: 'smooth' }); }}
                     className={cn(
                       "w-8 h-8 rounded-lg text-[10px] font-black transition-all",
                       currentPage === pageNum 
                         ? "bg-blue-600 text-white shadow-lg shadow-blue-500/20" 
                         : "bg-white dark:bg-slate-900 text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-800"
                     )}
                   >
                     {pageNum}
                   </button>
                 );
              })}
            </div>
            <Button 
              variant="secondary" 
              size="sm" 
              disabled={currentPage === totalPages}
              onClick={() => { setCurrentPage(prev => Math.min(prev + 1, totalPages)); window.scrollTo({ top: 0, behavior: 'smooth' }); }}
              className="rounded-xl px-4 py-2 text-[10px] uppercase font-black tracking-widest disabled:opacity-20"
            >
              Next Segment
            </Button>
          </div>
        )}
      </main>
    </div>
  );
};
