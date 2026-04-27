import { Job, UserProfile } from './types';

export const API_BASE_URL = 'http://localhost:8000/api/v1';

export const MOCK_JOBS: Job[] = [];

export const INITIAL_PROFILE: UserProfile = {
  name: "",
  role: "",
  skills: [],
  experience: "",
  completeness: 0,
  avatar: "",
  bio: "",
  resumeName: "",
  email: "",
  phone: "",
  location: "",
  timeline: [],
  education: [],
  socials: {
    linkedin: "",
    github: "",
    twitter: ""
  }
};
