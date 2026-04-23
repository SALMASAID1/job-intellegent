export interface Job {
  id: string;
  title: string;
  company: string;
  location: string;
  type: string;
  salary?: string;
  postedDate: string;
  description: string;
  requirements: string[];
  matchScore: number;
  matchReason?: string;
  skills: string[];
  category: string;
}

export interface TimelineEntry {
  title: string;
  company: string;
  period: string;
  description: string;
}

export interface EducationEntry {
  degree: string;
  school: string;
  year: string;
}

export interface UserProfile {
  name: string;
  role: string;
  skills: string[];
  experience: string;
  completeness: number;
  avatar?: string;
  bio?: string;
  resumeName?: string;
  email?: string;
  phone?: string;
  location?: string;
  timeline?: TimelineEntry[];
  education?: EducationEntry[];
  socials?: {
    linkedin?: string;
    github?: string;
    twitter?: string;
  };
}

export interface AuthState {
  user: UserProfile | null;
  isAuthenticated: boolean;
  isProcessingCV: boolean;
}
