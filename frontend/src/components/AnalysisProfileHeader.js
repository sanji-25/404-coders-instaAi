import { motion } from 'framer-motion';
import { Button } from '@/components/ui/button';
import { ArrowLeft, TrendingUp, FileDown, Copy, Check } from 'lucide-react';
import ThemeToggle from '@/components/ThemeToggle';

const AnalysisProfileHeader = ({ 
  navigate, 
  headerOpacity, 
  downloadPDF, 
  copyToClipboard, 
  downloadingPdf, 
  copied 
}) => {
  return (
    <motion.header
      style={{ opacity: headerOpacity }}
      className="border-b border-border bg-background/90 backdrop-blur-md sticky top-0 z-50"
    >
      <div className="w-full max-w-[1440px] mx-auto px-4 md:px-8 py-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-4">
            <motion.div whileHover={{ scale: 1.1 }} whileTap={{ scale: 0.95 }}>
              <Button onClick={() => navigate('/')} variant="ghost" className="hover:bg-muted" data-testid="back-button">
                <ArrowLeft className="w-5 h-5" strokeWidth={1.5} />
              </Button>
            </motion.div>
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-[#002FA7] rounded-sm flex items-center justify-center">
                <TrendingUp className="w-6 h-6 text-white" strokeWidth={2} />
              </div>
              <h1 className="text-2xl font-bold text-foreground" style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }}>
                Business Intelligence Report
              </h1>
            </div>
          </div>
          <div className="flex items-center space-x-3">
            <ThemeToggle />
            <motion.div whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }}>
              <Button
                onClick={downloadPDF}
                disabled={downloadingPdf}
                className="bg-[#00A651] hover:bg-[#008A43] text-white"
                data-testid="download-pdf-button"
              >
                <FileDown className="w-4 h-4 mr-2" />
                <span className="text-sm" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
                  {downloadingPdf ? 'Generating...' : 'Download PDF'}
                </span>
              </Button>
            </motion.div>
            <motion.div whileHover={{ scale: 1.05 }} whileTap={{ scale: 0.95 }}>
              <Button
                onClick={copyToClipboard}
                variant="outline"
                className="border-border hover:bg-muted"
                data-testid="copy-json-button"
              >
                {copied ? <Check className="w-4 h-4 mr-2" /> : <Copy className="w-4 h-4 mr-2" />}
                <span className="text-sm" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
                  {copied ? 'Copied' : 'Export JSON'}
                </span>
              </Button>
            </motion.div>
          </div>
        </div>
      </div>
    </motion.header>
  );
};

export default AnalysisProfileHeader;
