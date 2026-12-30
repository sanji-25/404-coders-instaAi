import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import { useAuth } from '@/contexts/AuthContext';

// Modular Components
import LandingHeader from '@/components/Landing/LandingHeader';
import HeroSection from '@/components/Landing/HeroSection';
import FeaturesSection from '@/components/Landing/FeaturesSection';

const LandingPage = () => {
  const navigate = useNavigate();
  const { user, logout } = useAuth();
  const [comparisonMode, setComparisonMode] = useState(false);
  
  // Profile 1 State
  const [profile1Url, setProfile1Url] = useState('');
  const [profile1Bio, setProfile1Bio] = useState('');
  const [profile1Captions, setProfile1Captions] = useState('');
  
  // Profile 2 State
  const [profile2Url, setProfile2Url] = useState('');
  const [profile2Bio, setProfile2Bio] = useState('');
  const [profile2Captions, setProfile2Captions] = useState('');

  const handleAnalyze = () => {
    if (!profile1Url.trim() || (comparisonMode && !profile2Url.trim())) return;

    const profile1Data = {
      url: profile1Url.trim(),
      bio: profile1Bio,
      captions: profile1Captions
    };

    if (comparisonMode) {
      const profile2Data = {
        url: profile2Url.trim(),
        bio: profile2Bio,
        captions: profile2Captions
      };
      navigate('/comparison', { state: { profile1: profile1Data, profile2: profile2Data } });
    } else {
      navigate('/analysis', { state: { profile: profile1Data } });
    }
  };

  return (
    <div className="min-h-screen bg-background overflow-hidden">
      {/* Animated Background Elements */}
      <div className="fixed inset-0 pointer-events-none overflow-hidden">
        <motion.div
          className="absolute top-20 right-20 w-64 h-64 bg-[#002FA7]/5 rounded-full blur-3xl"
          animate={{ scale: [1, 1.2, 1], opacity: [0.3, 0.5, 0.3] }}
          transition={{ duration: 8, repeat: Infinity, ease: 'easeInOut' }}
        />
        <motion.div
          className="absolute bottom-20 left-20 w-80 h-80 bg-[#FFD600]/5 rounded-full blur-3xl"
          animate={{ scale: [1, 1.3, 1], opacity: [0.2, 0.4, 0.2] }}
          transition={{ duration: 10, repeat: Infinity, ease: 'easeInOut', delay: 1 }}
        />
      </div>

      {/* Header - Modular Component */}
      <LandingHeader user={user} logout={logout} />

      <main>
        {/* Hero & Input Form - Modular Component */}
        <HeroSection 
          comparisonMode={comparisonMode}
          setComparisonMode={setComparisonMode}
          profile1Url={profile1Url}
          setProfile1Url={setProfile1Url}
          profile1Bio={profile1Bio}
          setProfile1Bio={setProfile1Bio}
          profile1Captions={profile1Captions}
          setProfile1Captions={setProfile1Captions}
          profile2Url={profile2Url}
          setProfile2Url={setProfile2Url}
          profile2Bio={profile2Bio}
          setProfile2Bio={setProfile2Bio}
          profile2Captions={profile2Captions}
          setProfile2Captions={setProfile2Captions}
          handleAnalyze={handleAnalyze}
        />

        {/* Value Proposition - Modular Component */}
        <FeaturesSection />
      </main>

      {/* Footer Branding */}
      <footer className="w-full max-w-[1440px] mx-auto px-4 md:px-8 py-12 border-t border-border/50 text-center">
        <p className="text-sm text-muted-foreground font-medium" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
          &copy; {new Date().getFullYear()} ThaFam Intelligence. All rights reserved.
        </p>
      </footer>
    </div>
  );
};

export default LandingPage;
