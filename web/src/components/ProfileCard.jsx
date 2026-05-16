import { Card, Button, Badge } from './UI';
import { Settings, CheckCircle2, FileText, Upload, Loader2 } from 'lucide-react';
import { useRef, useState } from 'react';
import { motion } from 'motion/react';
import { API_BASE_URL } from '../constants';

export const ProfileCard = ({ profile, onUpdateProfile, onViewProfile }) => {
  const fileInputRef = useRef(null);
  const [isUploading, setIsUploading] = useState(false);

  const handleFileChange = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;

    console.log("DEBUG: Starting CV upload for", file.name);
    setIsUploading(true);

    try {
      const form = new FormData();
      form.append('file', file);

      console.log("DEBUG: Fetching", `${API_BASE_URL}/resume/parse`);
      const token = localStorage.getItem('access_token');
      const headers = {};
      if (token) headers['Authorization'] = `Bearer ${token}`;

      const response = await fetch(`${API_BASE_URL}/resume/parse`, {
        method: 'POST',
        headers: headers,
        body: form
      });

      if (!response.ok) {
        const errorText = await response.text();
        console.error("DEBUG: Backend error", response.status, errorText);
        throw new Error(`Resume parse failed: ${response.status}`);
      }

      const parsed = await response.json();
      console.log("DEBUG: Parsed response", parsed);

      onUpdateProfile({
        resumeName: file.name,
        role: parsed.title_preference || profile?.role || '',
        skills: parsed.skills ? Array.from(new Set([...(profile?.skills || []), ...parsed.skills])) : (profile?.skills || []),
        location: parsed.location || profile?.location || '',
        completeness: Math.min(100, (profile?.completeness || 0) + 30),
        bio: 'Parsed from updated resume session.'
      });
    } catch (err) {
      console.error("DEBUG: Upload/Parse catch error", err);
      onUpdateProfile({ resumeName: file.name });
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <Card className="p-6 relative group overflow-hidden border-slate-200/50 dark:border-slate-800">
      <div className="absolute top-0 right-0 w-32 h-32 bg-blue-500/5 blur-3xl -mr-16 -mt-16 group-hover:bg-blue-500/10 transition-all duration-700"></div>

      <div className="flex items-center gap-4 mb-6 relative z-10">
        <div className="relative shrink-0 cursor-pointer group/avatar" onClick={onViewProfile}>
          <div className="w-16 h-16 bg-blue-100 dark:bg-blue-900/30 rounded-2xl flex items-center justify-center text-blue-700 dark:text-blue-400 font-black text-xl border border-blue-200/50 dark:border-blue-800 shadow-inner group-hover/avatar:scale-105 transition-transform duration-500">
            {profile.name.split(' ').map(n => n[0]).join('')}
          </div>
          <div className="absolute -bottom-1 -right-1 bg-white dark:bg-slate-900 rounded-full p-1 border border-slate-100 dark:border-slate-800 shadow-lg">
            <CheckCircle2 className="w-4 h-4 text-blue-500 fill-blue-50 dark:fill-blue-900/20" />
          </div>
        </div>
        <div className="min-w-0 cursor-pointer" onClick={onViewProfile}>
          <h2 className="font-black text-slate-800 dark:text-slate-100 tracking-tight truncate leading-tight hover:text-blue-600 transition-colors uppercase text-sm tracking-widest">{profile.name}</h2>
          <p className="text-[10px] text-slate-400 font-black uppercase tracking-[0.2em] mt-1">{profile.role}</p>
        </div>
        <Button variant="ghost" size="sm" className="ml-auto p-2 h-auto rounded-xl hover:bg-slate-100 dark:hover:bg-slate-800" onClick={onViewProfile}>
          <Settings className="w-4 h-4 text-slate-400" />
        </Button>
      </div>

      <div className="space-y-6 relative z-10" onClick={onViewProfile} style={{ cursor: 'pointer' }}>
        {profile.resumeName && (
          <div className="flex items-center gap-3 p-3 bg-slate-50 dark:bg-slate-800/50 rounded-xl border border-slate-100 dark:border-slate-800 group/file hover:bg-white dark:hover:bg-slate-800 hover:shadow-md transition-all">
            <div className="w-8 h-8 bg-blue-100 dark:bg-blue-900/30 rounded-lg flex items-center justify-center shrink-0 group-hover/file:bg-blue-600 transition-colors">
              <FileText className="w-4 h-4 text-blue-600 group-hover/file:text-white transition-colors" />
            </div>
            <div className="min-w-0">
              <p className="text-[11px] font-bold text-slate-700 dark:text-slate-200 truncate">{profile.resumeName}</p>
              <p className="text-[9px] text-slate-400 uppercase font-black tracking-widest">Active Source Index</p>
            </div>
          </div>
        )}

        <div>
          <div className="flex justify-between items-end mb-2">
            <span className="text-[10px] font-black text-slate-400 uppercase tracking-widest">Index Potential</span>
            <span className="text-xs font-black text-blue-600 dark:text-blue-400">{profile.completeness}%</span>
          </div>
          <div className="h-2 w-full bg-slate-100 dark:bg-slate-800 rounded-full overflow-hidden shadow-inner">
            <motion.div
              initial={{ width: 0 }}
              animate={{ width: `${profile.completeness}%` }}
              transition={{ duration: 1.5, ease: "easeOut" }}
              className="h-full bg-gradient-to-r from-blue-500 to-blue-600 rounded-full shadow-[0_0_10px_rgba(59,130,246,0.3)]"
            />
          </div>
        </div>

        <div>
          <h3 className="text-[9px] font-black text-slate-400 mb-3 uppercase tracking-[0.2em]">Validated Skills</h3>
          <div className="flex flex-wrap gap-2">
            {(profile?.skills || []).map(skill => (
              <Badge key={skill} color="blue" className="px-3 py-1 hover:bg-blue-100 dark:hover:bg-blue-900/40 hover:border-blue-300 dark:hover:border-blue-700 transition-all cursor-default">
                {skill}
              </Badge>
            ))}
          </div>
        </div>

        <input
          type="file"
          id="profile-resume-upload"
          ref={fileInputRef}
          className="hidden"
          accept=".pdf,.doc,.docx"
          onChange={handleFileChange}
          onClick={(e) => e.stopPropagation()}
        />

        <Button
          variant="secondary"
          size="md"
          className="w-full text-xs py-3.5 border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-400 hover:text-blue-600 dark:hover:text-blue-400 hover:border-blue-200 dark:hover:border-blue-800 group/btn transition-all mt-4"
          onClick={(e) => {
            e.stopPropagation();
            fileInputRef.current?.click();
          }}
          disabled={isUploading}
        >
          {isUploading ? (
            <Loader2 className="w-4 h-4 animate-spin text-blue-600" />
          ) : (
            <Upload className="w-4 h-4 group-hover/btn:-translate-y-0.5 transition-transform" />
          )}
          <span className="ml-2">{profile.resumeName ? 'Deep Scan Resume' : 'Index Your Resume'}</span>
        </Button>
      </div>
    </Card>
  );
};
