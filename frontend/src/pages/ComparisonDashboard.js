import { useState, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import axios from 'axios';
import { Copy, Check } from 'lucide-react';
import { Button } from '@/components/ui/button';

// Core Components
import ProfileComparisonCard from '@/components/ProfileComparisonCard';
import MarketGapAnalysisCard from '@/components/MarketGapAnalysisCard';
import ComparisonHeader from '@/components/ComparisonHeader';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const ComparisonDashboard = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const [comparison, setComparison] = useState(null);
  const [loading, setLoading] = useState(true);
  const [copied, setCopied] = useState(false);
  const { profile1, profile2 } = location.state || {};

  useEffect(() => {
    if (!profile1 || !profile2) {
      navigate('/');
      return;
    }
    const compareProfiles = async () => {
      try {
        setLoading(true);
        const response = await axios.post(`${API}/compare`, { profile1, profile2 });
        setComparison(response.data);
      } catch (error) {
        console.error('Comparison failed:', error);
      } finally {
        setLoading(false);
      }
    };
    compareProfiles();
  }, [profile1, profile2, navigate]);

  const copyToClipboard = () => {
    if (!comparison) return;
    const jsonData = JSON.stringify(comparison, null, 2);
    navigator.clipboard.writeText(jsonData);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <motion.div initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} className="text-center">
          <motion.div animate={{ rotate: 360 }} transition={{ duration: 1, repeat: Infinity, ease: 'linear' }} className="w-16 h-16 border-4 border-[#002FA7] border-t-transparent rounded-full mx-auto mb-4" />
          <p className="text-muted-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>Comparing profiles...</p>
        </motion.div>
      </div>
    );
  }

  if (!comparison) return null;

  return (
    <div className="min-h-screen bg-background text-foreground">
      {/* Header - Modular Component */}
      <ComparisonHeader navigate={navigate} />

      {/* Dashboard Content */}
      <div className="w-full max-w-[1440px] mx-auto px-4 md:px-8 py-8">
        
        {/* Side-by-Side Profiles */}
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.5, delay: 0.2 }}
          className="grid md:grid-cols-2 gap-6 mb-8"
        >
          <ProfileComparisonCard
            analysis={comparison.profile1_analysis}
            profileNum={1}
            avatarUrl="https://images.pexels.com/photos/15863044/pexels-photo-15863044.jpeg?auto=compress&cs=tinysrgb&dpr=2&h=650&w=940"
          />
          <ProfileComparisonCard
            analysis={comparison.profile2_analysis}
            profileNum={2}
            avatarUrl="https://images.unsplash.com/photo-1769984867572-10dea95bd4f1?crop=entropy&cs=srgb&fm=jpg&ixid=M3w4NjA1NTJ8MHwxfHNlYXJjaHwxfHxtaW5pbWFsaXN0JTIwY29mZmVlJTIwc2hvcCUyMGxvZ298ZW58MHx8fHwxNzc1NzIyNTQ5fDA&ixlib=rb-4.1.0&q=85"
          />
        </motion.div>

        {/* Market Gap Analysis */}
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.4 }}
          whileHover={{ y: -3 }}
          className="border border-border bg-card p-8 mb-8 hover:shadow-lg transition-all duration-300"
          data-testid="market-gap-analysis"
        >
          <h2 className="text-2xl sm:text-3xl tracking-tight font-semibold text-foreground mb-6 pb-4 border-b border-border" style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }}>
            Market Gap Analysis
          </h2>

          <MarketGapAnalysisCard marketGapAnalysis={comparison.market_gap_analysis} />
        </motion.div>

        {/* JSON Export Panel - Terminal Style */}
        <motion.div
          initial={{ opacity: 0, y: 30 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5, delay: 0.6 }}
          className="border border-[#22C55E] bg-[#0A0C10] p-6 rounded-sm shadow-2xl"
          data-testid="json-export-panel"
        >
          <div className="flex items-center justify-between mb-4">
            <p className="text-xs tracking-[0.2em] uppercase font-bold text-[#22C55E]" style={{ fontFamily: 'IBM Plex Mono, monospace' }}>
              System Integration - JSON Output
            </p>
            <Button
              onClick={copyToClipboard}
              variant="ghost"
              className="text-[#22C55E] hover:bg-[#22C55E]/10"
              data-testid="copy-json-button"
            >
              {copied ? <Check className="w-4 h-4" /> : <Copy className="w-4 h-4" />}
              <span className="ml-2 text-sm" style={{ fontFamily: 'IBM Plex Mono, monospace' }}>
                {copied ? 'Copied' : 'Copy'}
              </span>
            </Button>
          </div>
          <pre className="text-[#22C55E] text-sm overflow-x-auto max-h-[300px]" style={{ fontFamily: 'IBM Plex Mono, monospace' }} data-testid="json-output">
            {JSON.stringify(comparison, null, 2)}
          </pre>
        </motion.div>
      </div>
    </div>
  );
};

export default ComparisonDashboard;