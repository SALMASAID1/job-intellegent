/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import { useState } from 'react';
import { AuthPage } from './pages/AuthPage';
import { DashboardPage } from './pages/DashboardPage';
import { JobSearchPage } from './pages/JobSearchPage';
import { ProfilePage } from './pages/ProfilePage';
import { INITIAL_PROFILE, API_BASE_URL } from './constants';
import { motion, AnimatePresence } from 'motion/react';

import { ThemeProvider } from './contexts/ThemeContext';

export default function App() {
  const [authState, setAuthState] = useState({
    user: null,
    isAuthenticated: false,
    isProcessingCV: false
  });

  const [currentPage, setCurrentPage] = useState('dashboard');

  // Handle successful authentication (either via login or CV upload)
  const handleAuth = (user) => {
    // Fill in detailed profile info if missing
    const fullProfile = { ...INITIAL_PROFILE, ...user };
    setAuthState({
      user: fullProfile,
      isAuthenticated: true,
      isProcessingCV: false
    });
  };

  const handleUpdateProfile = async (updatedProfile) => {
    console.log("DEBUG: Global state updating with", updatedProfile);
    
    setAuthState(prev => ({
      ...prev,
      user: prev.user ? { ...prev.user, ...updatedProfile } : null
    }));

    // If not guest, sync to backend
    if (!authState.user?.isGuest && updatedProfile) {
      const token = localStorage.getItem('access_token');
      if (token) {
        try {
          const payload = {
            name: updatedProfile.name !== undefined ? updatedProfile.name : authState.user.name,
            role: updatedProfile.role !== undefined ? updatedProfile.role : authState.user.role,
            bio: updatedProfile.bio !== undefined ? updatedProfile.bio : authState.user.bio,
            location: updatedProfile.location !== undefined ? updatedProfile.location : authState.user.location,
            email: updatedProfile.email !== undefined ? updatedProfile.email : authState.user.email,
            timeline: updatedProfile.timeline !== undefined ? updatedProfile.timeline : authState.user.timeline,
            education: updatedProfile.education !== undefined ? updatedProfile.education : authState.user.education,
          };
          
          await fetch(`${API_BASE_URL}/profile/`, {
            method: 'PUT',
            headers: {
              'Content-Type': 'application/json',
              'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify(payload)
          });
          console.log("DEBUG: Synced profile to backend");
        } catch (e) {
          console.error("DEBUG: Failed to persist profile updates to backend", e);
        }
      }
    }
  };
  const handleLogout = () => {
    setAuthState({
      user: null,
      isAuthenticated: false,
      isProcessingCV: false
    });
    setCurrentPage('dashboard');
  };

  // Simple state-based routing
  const renderContent = () => {
    if (!authState.isAuthenticated) {
      return <AuthPage onAuth={handleAuth} />;
    }

    const { user } = authState;
    if (!user) return null;

    return (
      <AnimatePresence mode="wait">
        {currentPage === 'dashboard' && (
          <motion.div
            key="dashboard"
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: 20 }}
            className="w-full"
          >
            <DashboardPage
              profile={user}
              onNavigate={setCurrentPage}
              onLogout={handleLogout}
              onUpdateProfile={handleUpdateProfile}
            />
          </motion.div>
        )}
        {currentPage === 'search' && (
          <motion.div
            key="search"
            initial={{ opacity: 0, x: 20 }}
            animate={{ opacity: 1, x: 0 }}
            exit={{ opacity: 0, x: -20 }}
            className="w-full"
          >
            <JobSearchPage
              profile={user}
              onNavigate={setCurrentPage}
              onLogout={handleLogout}
              onBack={() => setCurrentPage('dashboard')}
            />
          </motion.div>
        )}
        {currentPage === 'profile' && (
          <motion.div
            key="profile"
            initial={{ opacity: 0, y: 20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            className="w-full"
          >
            <ProfilePage
              profile={user}
              onBack={() => setCurrentPage('dashboard')}
              onUpdateProfile={handleUpdateProfile}
            />
          </motion.div>
        )}
      </AnimatePresence>
    );
  };

  return (
    <ThemeProvider>
      <div className="min-h-screen font-sans antialiased text-slate-900 dark:text-slate-100 bg-white dark:bg-slate-950 transition-colors duration-300">
        {renderContent()}
      </div>
    </ThemeProvider>
  );
}
