import React from 'react';
import { UserProfile } from '../types';
import { Card, Badge, Button } from '../components/UI';
import { 
  ArrowLeft, Mail, Phone, MapPin, Linkedin, Github, Twitter, 
  Briefcase, GraduationCap, Award, ExternalLink, Edit3, 
  ChevronRight, Calendar, Building2, Terminal, Sun, Moon, X
} from 'lucide-react';
import { motion } from 'motion/react';
import { cn } from '../lib/utils';
import { useTheme } from '../contexts/ThemeContext';

interface ProfilePageProps {
  profile: UserProfile;
  onBack: () => void;
  onUpdateProfile: (profile: Partial<UserProfile>) => void;
}

export const ProfilePage = ({ profile, onBack, onUpdateProfile }: ProfilePageProps) => {
  const { theme, toggleTheme } = useTheme();
  const [isEditing, setIsEditing] = React.useState(false);
  const [editFormData, setEditFormData] = React.useState(profile);

  const handleSave = (e: React.FormEvent) => {
    e.preventDefault();
    onUpdateProfile(editFormData);
    setIsEditing(false);
  };

  return (
    <div className="min-h-screen bg-slate-50 dark:bg-slate-950 font-sans text-slate-900 dark:text-slate-100 overflow-x-hidden transition-colors duration-300">
      {/* Edit Modal */}
      {isEditing && (
        <div className="fixed inset-0 z-[100] flex items-center justify-center p-4">
          <motion.div 
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            className="absolute inset-0 bg-slate-900/60 backdrop-blur-sm"
            onClick={() => setIsEditing(false)}
          />
          <motion.div 
            initial={{ opacity: 0, scale: 0.95, y: 20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            className="relative w-full max-w-lg bg-white dark:bg-slate-900 rounded-3xl shadow-2xl border border-slate-200 dark:border-slate-800 overflow-hidden"
          >
            <div className="px-8 py-6 border-b border-slate-100 dark:border-slate-800 flex justify-between items-center">
              <div>
                <h3 className="text-lg font-black text-slate-900 dark:text-white tracking-tight">Configure Identity</h3>
                <p className="text-[10px] font-black text-slate-400 uppercase tracking-widest mt-0.5">Protocol Updates</p>
              </div>
              <button 
                onClick={() => setIsEditing(false)}
                className="p-2 hover:bg-slate-100 dark:hover:bg-slate-800 rounded-xl transition-colors text-slate-400"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            
            <form onSubmit={handleSave} className="p-8 space-y-6">
              <div className="grid grid-cols-2 gap-4">
                <div className="space-y-2">
                  <label className="text-[10px] font-black text-slate-400 uppercase tracking-widest ml-1">Full Name</label>
                  <input 
                    type="text" 
                    value={editFormData.name}
                    onChange={(e) => setEditFormData({...editFormData, name: e.target.value})}
                    className="w-full bg-slate-50 dark:bg-slate-800/50 border border-slate-200 dark:border-slate-700 rounded-xl px-4 py-3 text-xs font-bold focus:ring-2 focus:ring-blue-500 outline-none transition-all dark:text-white"
                    placeholder="e.g. Salma Said"
                  />
                </div>
                <div className="space-y-2">
                  <label className="text-[10px] font-black text-slate-400 uppercase tracking-widest ml-1">Professional Role</label>
                  <input 
                    type="text" 
                    value={editFormData.role}
                    onChange={(e) => setEditFormData({...editFormData, role: e.target.value})}
                    className="w-full bg-slate-50 dark:bg-slate-800/50 border border-slate-200 dark:border-slate-700 rounded-xl px-4 py-3 text-xs font-bold focus:ring-2 focus:ring-blue-500 outline-none transition-all dark:text-white"
                    placeholder="e.g. AI Engineer"
                  />
                </div>
              </div>

              <div className="space-y-2">
                <label className="text-[10px] font-black text-slate-400 uppercase tracking-widest ml-1">Identity Access (Email)</label>
                <input 
                  type="email" 
                  value={editFormData.email}
                  onChange={(e) => setEditFormData({...editFormData, email: e.target.value})}
                  className="w-full bg-slate-50 dark:bg-slate-800/50 border border-slate-200 dark:border-slate-700 rounded-xl px-4 py-3 text-xs font-bold focus:ring-2 focus:ring-blue-500 outline-none transition-all dark:text-white"
                  placeholder="name@email.com"
                />
              </div>

              <div className="space-y-2">
                <label className="text-[10px] font-black text-slate-400 uppercase tracking-widest ml-1">Base Location</label>
                <input 
                  type="text" 
                  value={editFormData.location}
                  onChange={(e) => setEditFormData({...editFormData, location: e.target.value})}
                  className="w-full bg-slate-50 dark:bg-slate-800/50 border border-slate-200 dark:border-slate-700 rounded-xl px-4 py-3 text-xs font-bold focus:ring-2 focus:ring-blue-500 outline-none transition-all dark:text-white"
                  placeholder="e.g. London, UK"
                />
              </div>

              <div className="space-y-2">
                <label className="text-[10px] font-black text-slate-400 uppercase tracking-widest ml-1">Bio Intelligence</label>
                <textarea 
                  value={editFormData.bio}
                  onChange={(e) => setEditFormData({...editFormData, bio: e.target.value})}
                  className="w-full bg-slate-50 dark:bg-slate-800/50 border border-slate-200 dark:border-slate-700 rounded-xl px-4 py-3 text-xs font-medium focus:ring-2 focus:ring-blue-500 outline-none transition-all min-h-[100px] resize-none dark:text-white"
                  placeholder="Briefly describe your trajectory..."
                />
              </div>

              <div className="pt-4 flex gap-3">
                <Button 
                  type="button"
                  variant="secondary" 
                  className="flex-1 rounded-2xl h-12 text-[11px] font-black uppercase tracking-widest"
                  onClick={() => setIsEditing(false)}
                >
                  Discard
                </Button>
                <Button 
                  type="submit"
                  className="flex-1 rounded-2xl h-12 text-[11px] font-black uppercase tracking-widest shadow-xl shadow-blue-500/20"
                >
                  Commit Changes
                </Button>
              </div>
            </form>
          </motion.div>
        </div>
      )}

      {/* Premium Header - Glassmorphism */}
      <header className="bg-white/70 dark:bg-slate-900/70 backdrop-blur-md border-b border-slate-200/50 dark:border-slate-800 sticky top-0 z-40 h-16 flex items-center px-6 transition-colors">
        <div className="max-w-7xl mx-auto w-full flex items-center justify-between">
          <button onClick={onBack} className="flex items-center gap-2 text-slate-400 hover:text-blue-600 transition-colors text-[10px] font-black uppercase tracking-widest group">
            <div className="p-1.5 bg-slate-100 dark:bg-slate-800 rounded-lg group-hover:bg-blue-600 group-hover:text-white transition-colors">
              <ArrowLeft className="w-3.5 h-3.5" />
            </div>
            Protocol Index
          </button>
          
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
              className="border-slate-200 dark:border-slate-700 h-11 px-6 rounded-xl hover:shadow-md"
              onClick={() => {
                setEditFormData(profile);
                setIsEditing(true);
              }}
            >
              <Edit3 className="w-3.5 h-3.5" />
              Configure Identity
            </Button>
            <div className="w-10 h-10 rounded-xl bg-blue-600 flex items-center justify-center text-white text-[11px] font-black shadow-xl shadow-blue-500/20">
              {profile.name[0]}
            </div>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-6 py-12">
        <div className="grid grid-cols-12 gap-8">
          
          {/* Left Column: Identity Card (4/12) */}
          <aside className="col-span-12 lg:col-span-4 space-y-6">
            <Card className="p-8 relative overflow-hidden border-slate-200/40 dark:border-slate-800">
              <div className="absolute top-0 right-0 w-48 h-48 bg-blue-500/5 blur-3xl -mr-24 -mt-24"></div>
              
              <div className="relative z-10 flex flex-col items-center text-center">
                <div className="w-24 h-24 bg-blue-100 dark:bg-blue-900/30 rounded-3xl flex items-center justify-center text-blue-700 dark:text-blue-400 font-black text-3xl border-2 border-white dark:border-slate-800 shadow-2xl mb-6 ring-8 ring-blue-50/50 dark:ring-blue-900/20">
                  {profile.name.split(' ').map(n => n[0]).join('')}
                </div>
                <h2 className="text-2xl font-black text-slate-900 dark:text-white tracking-tighter mb-1">{profile.name}</h2>
                <p className="text-[10px] font-black text-blue-600 dark:text-blue-400 uppercase tracking-[0.3em] mb-6">{profile.role}</p>
                
                <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed font-medium mb-8">
                  {profile.bio || "No biography indexed in the current protocol session."}
                </p>

                <div className="w-full space-y-3 pt-6 border-t border-slate-100 dark:border-slate-800">
                  <div className="flex items-center gap-3 text-slate-500">
                    <Mail className="w-4 h-4 text-slate-400 shrink-0" />
                    <span className="text-xs font-bold dark:text-slate-300">{profile.email || "alex.j@nexus.io"}</span>
                  </div>
                  <div className="flex items-center gap-3 text-slate-500">
                    <MapPin className="w-4 h-4 text-slate-400 shrink-0" />
                    <span className="text-xs font-bold dark:text-slate-300">{profile.location || "San Francisco, CA"}</span>
                  </div>
                </div>

                <div className="flex gap-4 mt-8 pt-8 border-t border-slate-100 dark:border-slate-800 w-full justify-center">
                  <button 
                    onClick={() => window.open('https://linkedin.com', '_blank')}
                    className="p-3 bg-slate-50 dark:bg-slate-800 rounded-xl hover:bg-blue-600 hover:text-white text-slate-400 transition-all border border-slate-100 dark:border-slate-800 shadow-sm"
                  >
                    <Linkedin className="w-4 h-4" />
                  </button>
                  <button 
                    onClick={() => window.open('https://github.com', '_blank')}
                    className="p-3 bg-slate-50 dark:bg-slate-800 rounded-xl hover:bg-slate-900 dark:hover:bg-slate-700 hover:text-white text-slate-400 transition-all border border-slate-100 dark:border-slate-800 shadow-sm"
                  >
                    <Github className="w-4 h-4" />
                  </button>
                  <button 
                    onClick={() => window.open('https://twitter.com', '_blank')}
                    className="p-3 bg-slate-50 dark:bg-slate-800 rounded-xl hover:bg-blue-400 hover:text-white text-slate-400 transition-all border border-slate-100 dark:border-slate-800 shadow-sm"
                  >
                    <Twitter className="w-4 h-4" />
                  </button>
                </div>
              </div>
            </Card>

            <Card className="p-6 border-slate-200/40 dark:border-slate-800">
              <h3 className="text-[10px] font-black text-slate-400 mb-6 uppercase tracking-[0.3em]">Neural Skills Index</h3>
              <div className="space-y-4">
                {profile.skills.map((skill, i) => (
                  <div key={skill} className="space-y-2">
                    <div className="flex justify-between items-end">
                      <span className="text-[11px] font-bold text-slate-700 dark:text-slate-300">{skill}</span>
                      <span className="text-[9px] font-black text-blue-600 dark:text-blue-400 uppercase">9{i % 4 + 2}% Relevancy</span>
                    </div>
                    <div className="h-1.5 w-full bg-slate-100 dark:bg-slate-800 rounded-full overflow-hidden">
                      <motion.div 
                        initial={{ width: 0 }}
                        animate={{ width: `${90 + (i % 5)}%` }}
                        transition={{ duration: 1.5, delay: i * 0.1 }}
                        className="h-full bg-gradient-to-r from-blue-500 to-blue-600 rounded-full"
                      />
                    </div>
                  </div>
                ))}
              </div>
            </Card>
          </aside>

          {/* Right Column: Content (8/12) */}
          <div className="col-span-12 lg:col-span-8 space-y-8">
            
            {/* Career Timeline */}
            <section className="space-y-6">
              <div className="flex items-center gap-3">
                <div className="p-2 bg-blue-600 rounded-xl shadow-lg shadow-blue-500/20">
                  <Briefcase className="w-4 h-4 text-white" />
                </div>
                <h2 className="text-xl font-black text-slate-800 dark:text-white tracking-tight">Professional Trajectory</h2>
              </div>

              <div className="space-y-6 relative ml-4 pl-8 border-l-2 border-slate-100 dark:border-slate-800">
                {(profile.timeline || []).map((entry, i) => (
                  <motion.div 
                    key={i}
                    initial={{ opacity: 0, x: 20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: i * 0.2 }}
                    className="relative"
                  >
                    <div className="absolute -left-[41px] top-4 w-4 h-4 rounded-full bg-white dark:bg-slate-900 border-4 border-blue-600 shadow-xl shadow-blue-500/20 z-10"></div>
                    <Card className="p-6 hover:border-blue-200 dark:hover:border-blue-900 transition-all group">
                      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 mb-4">
                        <div>
                          <h4 className="font-bold text-slate-900 dark:text-white text-sm">{entry.title}</h4>
                          <div className="flex items-center gap-2 mt-1">
                            <Building2 className="w-3.5 h-3.5 text-slate-400 dark:text-slate-500" />
                            <span className="text-[10px] font-black text-slate-400 dark:text-slate-500 uppercase tracking-widest">{entry.company}</span>
                          </div>
                        </div>
                        <Badge color="blue" className="bg-blue-50/50 self-start sm:self-center">
                          {entry.period}
                        </Badge>
                      </div>
                      <p className="text-xs text-slate-500 dark:text-slate-400 leading-relaxed font-medium">
                        {entry.description}
                      </p>
                    </Card>
                  </motion.div>
                ))}
              </div>
            </section>

            {/* Education & Projects (2 Column) */}
            <div className="grid grid-cols-2 gap-8">
              <section className="space-y-6">
                <div className="flex items-center gap-3">
                  <div className="p-2 bg-blue-600 rounded-xl shadow-lg shadow-blue-500/20">
                    <GraduationCap className="w-4 h-4 text-white" />
                  </div>
                  <h2 className="text-lg font-black text-slate-800 dark:text-white tracking-tight leading-none">Education</h2>
                </div>
                
                <div className="space-y-4">
                  {(profile.education || []).map((edu, i) => (
                    <Card key={i} className="p-5 border-slate-200/40 dark:border-slate-800 hover:bg-slate-50/50 dark:hover:bg-slate-800 transition-colors">
                      <h4 className="font-bold text-slate-900 dark:text-slate-100 text-xs mb-1">{edu.degree}</h4>
                      <p className="text-[10px] font-black text-slate-400 dark:text-slate-500 uppercase tracking-widest leading-relaxed">
                        {edu.school} • {edu.year}
                      </p>
                    </Card>
                  ))}
                </div>
              </section>

              <section className="space-y-6">
                <div className="flex items-center gap-3">
                  <div className="p-2 bg-blue-600 rounded-xl shadow-lg shadow-blue-500/20">
                    <Terminal className="w-4 h-4 text-white" />
                  </div>
                  <h2 className="text-lg font-black text-slate-800 dark:text-white tracking-tight leading-none">System Projects</h2>
                </div>
                
                <div className="space-y-4">
                  <Card className="p-5 border-slate-200/40 dark:border-slate-800 hover:shadow-xl hover:shadow-blue-500/5 transition-all group">
                    <div className="flex justify-between items-center mb-2">
                       <h4 className="font-bold text-slate-900 dark:text-slate-100 text-xs">Neural API Gateway</h4>
                       <ExternalLink className="w-3 h-3 text-slate-300 dark:text-slate-600 group-hover:text-blue-600 transition-colors cursor-pointer" />
                    </div>
                    <p className="text-[10px] text-slate-500 dark:text-slate-400 font-medium mb-3">High-throughput proxy for large language model coordination.</p>
                    <div className="flex gap-2">
                      <Badge color="slate" className="text-[8px] px-1.5">Go</Badge>
                      <Badge color="slate" className="text-[8px] px-1.5">gRPC</Badge>
                    </div>
                  </Card>
                </div>
              </section>
            </div>

            {/* Document Assets */}
            <section className="pt-8 border-t border-slate-200/50 dark:border-slate-800">
              <h3 className="text-[10px] font-black text-slate-400 mb-6 uppercase tracking-[0.3em]">Protocol Assets</h3>
              <div className="flex gap-4">
                <Card 
                  onClick={() => alert("Protocol Insight: Loading indexed certifications. Your verified status is active.")}
                  className="flex-1 p-5 border-slate-200/40 dark:border-slate-800 hover:border-blue-200 dark:hover:border-blue-900 hover:shadow-lg hover:shadow-blue-500/5 transition-all group flex items-center gap-4 cursor-pointer"
                >
                  <div className="p-3 bg-blue-50 dark:bg-blue-900/30 rounded-xl group-hover:bg-blue-600 group-hover:text-white transition-colors">
                    <Award className="w-5 h-5 text-blue-600 dark:text-blue-400 transition-colors group-hover:text-white" />
                  </div>
                  <div>
                    <h4 className="font-bold text-slate-900 dark:text-slate-100 text-xs">Professional Certifications</h4>
                    <p className="text-[9px] font-black text-slate-400 dark:text-slate-500 uppercase tracking-widest mt-1">3 Documents Indexed</p>
                  </div>
                  <ChevronRight className="w-4 h-4 text-slate-300 dark:text-slate-600 ml-auto" />
                </Card>

                <Card 
                  onClick={() => alert("Protocol Insight: Synchronizing interview roadmap with current market trajectory.")}
                  className="flex-1 p-5 border-slate-200/40 dark:border-slate-800 hover:border-blue-200 dark:hover:border-blue-900 hover:shadow-lg hover:shadow-blue-500/5 transition-all group flex items-center gap-4 cursor-pointer"
                >
                  <div className="p-3 bg-blue-50 dark:bg-blue-900/30 rounded-xl group-hover:bg-blue-600 group-hover:text-white transition-colors">
                    <Calendar className="w-5 h-5 text-blue-600 dark:text-blue-400 transition-colors group-hover:text-white" />
                  </div>
                  <div>
                    <h4 className="font-bold text-slate-900 dark:text-slate-100 text-xs">Interview Roadmap</h4>
                    <p className="text-[9px] font-black text-slate-400 dark:text-slate-500 uppercase tracking-widest mt-1">Updated 2h ago</p>
                  </div>
                  <ChevronRight className="w-4 h-4 text-slate-300 dark:text-slate-600 ml-auto" />
                </Card>
              </div>
            </section>
          </div>
        </div>
      </main>
    </div>
  );
};
