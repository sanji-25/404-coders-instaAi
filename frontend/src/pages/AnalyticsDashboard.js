import { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import axios from 'axios';
import { useTheme } from '@/contexts/ThemeContext';

// Modular Components
import AnalyticsHeader from '@/components/Analytics/AnalyticsHeader';
import AnalyticsSummaryGrid from '@/components/Analytics/AnalyticsSummaryGrid';
import AnalyticsCharts from '@/components/Analytics/AnalyticsCharts';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const AnalyticsDashboard = () => {
  const { theme } = useTheme();
  const [analytics, setAnalytics] = useState(null);
  const [loading, setLoading] = useState(true);
  const [dateFilter, setDateFilter] = useState('all');
  const [categoryFilter, setCategoryFilter] = useState('all');

  useEffect(() => {
    const fetchAnalytics = async () => {
      try {
        setLoading(true);
        const response = await axios.get(`${API}/analytics`, {
          params: { date_filter: dateFilter, category_filter: categoryFilter }
        });
        setAnalytics(response.data);
      } catch (error) {
        console.error('Failed to fetch analytics:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchAnalytics();
  }, [dateFilter, categoryFilter]);

  const downloadCSV = () => {
    window.open(`${BACKEND_URL}/api/export/csv?date_filter=${dateFilter}&category_filter=${categoryFilter}`, '_blank');
  };

  const downloadExcel = () => {
    window.open(`${BACKEND_URL}/api/export/excel?date_filter=${dateFilter}&category_filter=${categoryFilter}`, '_blank');
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-background flex items-center justify-center">
        <motion.div initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} className="text-center">
          <motion.div animate={{ rotate: 360 }} transition={{ duration: 1, repeat: Infinity, ease: 'linear' }} className="w-16 h-16 border-4 border-[#002FA7] border-t-transparent rounded-full mx-auto mb-4" />
          <p className="text-muted-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>Loading analytics...</p>
        </motion.div>
      </div>
    );
  }

  if (!analytics) return null;

  return (
    <div className="min-h-screen bg-background">
      {/* Header - Modular Component with Filters */}
      <AnalyticsHeader 
        downloadCSV={downloadCSV}
        downloadExcel={downloadExcel}
        dateFilter={dateFilter}
        setDateFilter={setDateFilter}
        categoryFilter={categoryFilter}
        setCategoryFilter={setCategoryFilter}
      />

      <div className="w-full max-w-[1440px] mx-auto px-4 md:px-8 py-8">
        {/* Stats Grid - Modular Component */}
        <AnalyticsSummaryGrid analytics={analytics} />

        {/* Charts Section - Modular Component */}
        <AnalyticsCharts analytics={analytics} theme={theme} />
      </div>
    </div>
  );
};

export default AnalyticsDashboard;
