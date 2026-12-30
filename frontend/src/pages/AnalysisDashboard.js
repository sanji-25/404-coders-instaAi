import { useState, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import { motion, useScroll, useTransform } from 'framer-motion';
import axios from 'axios';
import { Lightbulb } from 'lucide-react';
import jsPDF from 'jspdf';

// Core Components
import EngagementMetricsCard from '@/components/EngagementMetricsCard';
import RecommendationsCard from '@/components/RecommendationsCard';

// Modular Refactored Components
import CRMIntelligenceCard from '@/components/CRMIntelligenceCard';
import AnalysisProfileHeader from '@/components/AnalysisProfileHeader';
import ExecutiveSummaryCard from '@/components/ExecutiveSummaryCard';
import ContentAnalysisGrid from '@/components/ContentAnalysisGrid';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const FADE_IN_UP = {
  initial: { opacity: 0, y: 30 },
  whileInView: { opacity: 1, y: 0 },
  viewport: { once: true, margin: '-50px' },
  transition: { duration: 0.5, ease: 'easeOut' }
};

const AnalysisDashboard = () => {
  const location = useLocation();
  const navigate = useNavigate();
  const [analysis, setAnalysis] = useState(null);
  const [loading, setLoading] = useState(true);
  const [copied, setCopied] = useState(false);
  const [downloadingPdf, setDownloadingPdf] = useState(false);
  const profile = location.state?.profile;
  const { scrollYProgress } = useScroll();
  const headerOpacity = useTransform(scrollYProgress, [0, 0.1], [1, 0.95]);

  useEffect(() => {
    if (!profile) {
      navigate('/');
      return;
    }

    const analyzeProfile = async () => {
      try {
        setLoading(true);
        const response = await axios.post(`${API}/analyze`, { profile });
        setAnalysis(response.data);
      } catch (error) {
        console.error('Analysis failed:', error);
      } finally {
        setLoading(false);
      }
    };

    analyzeProfile();
  }, [profile, navigate]);

  const copyToClipboard = () => {
    if (!analysis) return;
    const jsonData = JSON.stringify(analysis, null, 2);
    navigator.clipboard.writeText(jsonData);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const downloadPDF = async () => {
    if (!analysis) return;
    setDownloadingPdf(true);
    try {
      const pdf = new jsPDF('p', 'mm', 'a4');
      const margin = 20;
      const pageWidth = pdf.internal.pageSize.getWidth();
      const pageHeight = pdf.internal.pageSize.getHeight();
      let yPos = 30;

      // Header
      pdf.setFillColor(0, 47, 167);
      pdf.rect(0, 0, pageWidth, 25, 'F');
      pdf.setFontSize(22);
      pdf.setTextColor(255, 255, 255);
      pdf.text('INSTAAI INTELLIGENCE REPORT', margin, 17);

      // Business Info
      yPos = 40;
      pdf.setFontSize(18);
      pdf.setTextColor(10, 12, 16);
      pdf.text(analysis.business_name.toUpperCase(), margin, yPos);
      yPos += 10;
      pdf.setFontSize(10);
      pdf.setTextColor(75, 85, 99);
      pdf.text(`CATEGORY: ${analysis.category} | INTEREST: ${analysis.interest_level}`, margin, yPos);
      yPos += 15;

      pdf.setFontSize(12);
      pdf.setTextColor(10, 12, 16);
      pdf.text('BUSINESS DESCRIPTION', margin, yPos);
      yPos += 8;
      pdf.setFontSize(10);
      pdf.setTextColor(75, 85, 99);
      const descLines = pdf.splitTextToSize(analysis.business_description || 'N/A', pageWidth - 2 * margin);
      pdf.text(descLines, margin, yPos);
      yPos += (descLines.length * 6) + 15;

      // Stats Table Placeholder
      pdf.setDrawColor(229, 231, 235);
      pdf.line(margin, yPos, pageWidth - margin, yPos);
      yPos += 10;

      pdf.setFontSize(12);
      pdf.setTextColor(10, 12, 16);
      pdf.text('IDENTIFIED SERVICES', margin, yPos);
      yPos += 8;
      pdf.setFontSize(10);
      pdf.setTextColor(75, 85, 99);
      analysis.service_tags.forEach((tag) => {
        if (yPos > pageHeight - 30) { pdf.addPage(); yPos = margin; }
        pdf.text(`- ${tag.name} (${tag.confidence})`, margin + 5, yPos);
        yPos += 6;
      });
      yPos += 10;

      pdf.setFontSize(12);
      pdf.setTextColor(10, 12, 16);
      pdf.text('AI-GENERATED INSIGHT', margin, yPos);
      yPos += 8;
      pdf.setFontSize(10);
      pdf.setTextColor(75, 85, 99);
      const insightLines = pdf.splitTextToSize(analysis.ai_insight, pageWidth - 2 * margin);
      pdf.text(insightLines, margin, yPos);
      yPos += (insightLines.length * 6) + 15;

      if (yPos > pageHeight - 60) { pdf.addPage(); yPos = margin; }
      pdf.setFontSize(12);
      pdf.setTextColor(10, 12, 16);
      pdf.text('RECOMMENDATIONS', margin, yPos);
      yPos += 8;
      pdf.setFontSize(10);
      pdf.setTextColor(75, 85, 99);
      analysis.recommendations.forEach((rec, i) => {
        if (yPos > pageHeight - 20) { pdf.addPage(); yPos = margin; }
        const recLines = pdf.splitTextToSize(`${i + 1}. ${rec}`, pageWidth - 2 * margin - 5);
        pdf.text(recLines, margin, yPos);
        yPos += (recLines.length * 6) + 4;
      });

      pdf.save(`${analysis.business_name.replace(/[^a-zA-Z0-9]/g, '_')}_Business_Report.pdf`);
    } catch (error) {
      console.error('PDF Generation failed:', error);
    } finally {
      setDownloadingPdf(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <motion.div initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} transition={{ duration: 0.3 }} className="text-center">
          <motion.div animate={{ rotate: 360 }} transition={{ duration: 1, repeat: Infinity, ease: 'linear' }} className="w-16 h-16 border-4 border-[#002FA7] border-t-transparent rounded-full mx-auto mb-4" />
          <p className="text-muted-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>Analyzing profile...</p>
        </motion.div>
      </div>
    );
  }

  if (!analysis) return null;

  return (
    <div className="min-h-screen bg-background">
      {/* Header - Modular Component */}
      <AnalysisProfileHeader 
        navigate={navigate}
        headerOpacity={headerOpacity}
        downloadPDF={downloadPDF}
        copyToClipboard={copyToClipboard}
        downloadingPdf={downloadingPdf}
        copied={copied}
      />

      {/* Dashboard Content */}
      <div className="w-full max-w-[1440px] mx-auto px-4 md:px-8 py-8">
        
        {/* Executive Summary Section - Modular Component */}
        <ExecutiveSummaryCard analysis={analysis} />

        {/* Core Analysis Grid - Modular Component */}
        <ContentAnalysisGrid analysis={analysis} />

        {/* CRM & Sales Intelligence - Modular Component */}
        <CRMIntelligenceCard analysis={analysis} />

        {/* Engagement Metrics - Reusable Library Component */}
        <EngagementMetricsCard metrics={analysis.engagement_metrics} />

        {/* AI Insight & Strategy */}
        <motion.div {...FADE_IN_UP} whileHover={{ y: -3 }} className="border border-border bg-muted p-8 mb-6 hover:shadow-lg transition-all duration-300" data-testid="ai-insight-card">
          <div className="flex items-start space-x-4">
            <motion.div initial={{ rotate: -10, scale: 0.9 }} animate={{ rotate: 0, scale: 1 }} transition={{ type: 'spring', stiffness: 200 }} className="w-12 h-12 bg-[#002FA7] rounded-sm flex items-center justify-center flex-shrink-0">
              <Lightbulb className="w-6 h-6 text-white" strokeWidth={2} />
            </motion.div>
            <div className="flex-1">
              <h3 className="text-xl font-bold text-foreground mb-3" style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }}>AI-Generated Insight</h3>
              <p className="text-base leading-relaxed text-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }} data-testid="ai-insight">{analysis.ai_insight}</p>
            </div>
          </div>
        </motion.div>

        {/* Recommendations - Reusable Library Component */}
        <RecommendationsCard recommendations={analysis.recommendations} />

        {/* Hidden JSON for Export */}
        <div className="hidden">
          <pre data-testid="json-output">{JSON.stringify(analysis, null, 2)}</pre>
        </div>
      </div>
    </div>
  );
};

export default AnalysisDashboard;
