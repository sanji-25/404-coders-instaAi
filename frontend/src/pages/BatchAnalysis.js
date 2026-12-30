import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { motion } from 'framer-motion';
import axios from 'axios';
import ThemeToggle from '@/components/ThemeToggle';
import { ArrowLeft, TrendingUp, Loader } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { Label } from '@/components/ui/label';

// Modular Components
import BatchResultsTable from '@/components/Batch/BatchResultsTable';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const BatchAnalysis = () => {
  const navigate = useNavigate();
  const [urls, setUrls] = useState('');
  const [loading, setLoading] = useState(false);
  const [results, setResults] = useState(null);

  const handleBatchAnalyze = async () => {
    if (!urls.trim()) return;

    const urlList = urls.split('\n').filter(url => url.trim());
    if (urlList.length === 0) return;

    try {
      setLoading(true);
      setResults(null);
      
      const response = await axios.post(`${API}/batch-analyze`, {
        urls: urlList,
        auto_fetch: true
      });
      
      setResults(response.data);
    } catch (error) {
      console.error('Batch analysis failed:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-background">
      <motion.header
        initial={{ opacity: 0, y: -20 }}
        animate={{ opacity: 1, y: 0 }}
        className="border-b border-border bg-background/90 backdrop-blur-md sticky top-0 z-50"
      >
        <div className="w-full max-w-[1440px] mx-auto px-4 md:px-8 py-6">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <motion.div whileHover={{ scale: 1.1 }} whileTap={{ scale: 0.95 }}>
                <Button onClick={() => navigate('/')} variant="ghost" className="hover:bg-muted">
                  <ArrowLeft className="w-5 h-5" strokeWidth={1.5} />
                </Button>
              </motion.div>
              <div className="flex items-center space-x-3">
                <div className="w-10 h-10 bg-[#002FA7] rounded-sm flex items-center justify-center">
                  <TrendingUp className="w-6 h-6 text-white" strokeWidth={2} />
                </div>
                <h1 className="text-2xl font-bold text-foreground" style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }}>
                  Batch Analysis
                </h1>
              </div>
            </div>
            <ThemeToggle />
          </div>
        </div>
      </motion.header>

      <div className="w-full max-w-[1440px] mx-auto px-4 md:px-8 py-8">
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="max-w-4xl mx-auto"
        >
          <div className="border border-border p-8 bg-card mb-8">
            <h2 className="text-2xl font-bold text-foreground mb-4" style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }}>
              Analyze Multiple Profiles
            </h2>
            <p className="text-sm text-[#4B5563] mb-6" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
              Enter Instagram URLs (one per line, max 10). We&apos;ll automatically fetch and analyze all profiles.
            </p>

            <div className="mb-6">
              <Label htmlFor="urls" className="text-sm font-medium text-foreground mb-2 block">
                Instagram URLs
              </Label>
              <Textarea
                id="urls"
                value={urls}
                onChange={(e) => setUrls(e.target.value)}
                placeholder={`https://instagram.com/nike\nhttps://instagram.com/adidas\nhttps://instagram.com/puma`}
                className="min-h-[200px] font-mono text-sm"
                disabled={loading}
              />
            </div>

            <Button
              onClick={handleBatchAnalyze}
              disabled={!urls.trim() || loading}
              className="bg-[#002FA7] hover:bg-[#001F75] text-white px-8 py-6 text-base font-semibold w-full"
            >
              {loading ? (
                <>
                  <Loader className="w-5 h-5 mr-2 animate-spin" />
                  Analyzing...
                </>
              ) : (
                `Analyze ${urls.split('\n').filter(u => u.trim()).length} Profile(s)`
              )}
            </Button>
          </div>

          {/* Results Section - Modular Component */}
          <BatchResultsTable results={results} />
        </motion.div>
      </div>
    </div>
  );
};

export default BatchAnalysis;
