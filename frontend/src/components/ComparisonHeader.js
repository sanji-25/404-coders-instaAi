import { motion } from 'framer-motion';
import { ArrowLeft, TrendingUp } from 'lucide-react';
import { Button } from '@/components/ui/button';
import ThemeToggle from '@/components/ThemeToggle';

const ComparisonHeader = ({ navigate }) => {
  return (
    <motion.header
      initial={{ opacity: 0, y: -20 }}
      animate={{ opacity: 1, y: 0 }}
      className="border-b border-border bg-background/90 backdrop-blur-md sticky top-0 z-50"
    >
      <div className="w-full max-w-[1440px] mx-auto px-4 md:px-8 py-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <Button
              onClick={() => navigate('/')}
              variant="ghost"
              className="hover:bg-muted"
              data-testid="back-button"
            >
              <ArrowLeft className="w-5 h-5" strokeWidth={1.5} />
            </Button>
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-[#002FA7] rounded-sm flex items-center justify-center">
                <TrendingUp className="w-6 h-6 text-white" strokeWidth={2} />
              </div>
              <h1 className="text-2xl font-bold text-foreground" style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }}>
                Competitor Comparison
              </h1>
            </div>
          </div>
          <div className="flex items-center space-x-3">
            <ThemeToggle />
            <div className="hidden md:block text-xs tracking-[0.2em] uppercase font-bold text-muted-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
              Market Analysis
            </div>
          </div>
        </div>
      </div>
    </motion.header>
  );
};

export default ComparisonHeader;
