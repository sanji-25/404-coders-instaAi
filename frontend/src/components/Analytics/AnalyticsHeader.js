import { motion } from 'framer-motion';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, BarChart3, Download } from 'lucide-react';
import { Button } from '@/components/ui/button';
import ThemeToggle from '@/components/ThemeToggle';

import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Filter, FileSpreadsheet } from 'lucide-react';

const AnalyticsHeader = ({ 
  downloadCSV, 
  downloadExcel, 
  dateFilter, 
  setDateFilter, 
  categoryFilter, 
  setCategoryFilter 
}) => {
  const navigate = useNavigate();

  return (
    <motion.header 
      initial={{ opacity: 0, y: -20 }} 
      animate={{ opacity: 1, y: 0 }} 
      className="border-b border-border bg-background/90 backdrop-blur-md sticky top-0 z-50"
    >
      <div className="w-full max-w-[1440px] mx-auto px-4 md:px-8 py-4">
        {/* Top row: navigation + actions */}
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center space-x-4">
            <motion.div whileHover={{ scale: 1.1 }} whileTap={{ scale: 0.95 }}>
              <Button onClick={() => navigate('/')} variant="ghost" className="hover:bg-muted" data-testid="back-button">
                <ArrowLeft className="w-5 h-5" strokeWidth={1.5} />
              </Button>
            </motion.div>
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-[#002FA7] rounded-sm flex items-center justify-center">
                <BarChart3 className="w-6 h-6 text-white" strokeWidth={2} />
              </div>
              <h1 className="text-2xl font-bold text-foreground" style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }}>Analytics Dashboard</h1>
            </div>
          </div>
          <div className="flex items-center space-x-3">
            <ThemeToggle />
            <div className="flex items-center space-x-2">
              <Button onClick={downloadCSV} variant="outline" size="sm" className="border-border hidden md:flex" data-testid="download-csv">
                <Download className="w-4 h-4 mr-2" />
                CSV
              </Button>
              <Button onClick={downloadExcel} size="sm" className="bg-[#00A651] hover:bg-[#008A43] text-white" data-testid="download-excel">
                <FileSpreadsheet className="w-4 h-4 mr-2" />
                Excel
              </Button>
            </div>
          </div>
        </div>

        {/* Filter row */}
        <div className="flex items-center space-x-3 md:justify-end">
          <Filter className="w-4 h-4 text-muted-foreground" />
          <Select value={dateFilter} onValueChange={setDateFilter}>
            <SelectTrigger className="w-[140px]" data-testid="date-filter">
              <SelectValue placeholder="Time range" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All Time</SelectItem>
              <SelectItem value="7days">Last 7 Days</SelectItem>
              <SelectItem value="30days">Last 30 Days</SelectItem>
              <SelectItem value="90days">Last 90 Days</SelectItem>
            </SelectContent>
          </Select>
          <Select value={categoryFilter} onValueChange={setCategoryFilter}>
            <SelectTrigger className="w-[120px]" data-testid="category-filter">
              <SelectValue placeholder="Category" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All</SelectItem>
              <SelectItem value="B2B">B2B Only</SelectItem>
              <SelectItem value="B2C">B2C Only</SelectItem>
            </SelectContent>
          </Select>
        </div>
      </div>
    </motion.header>
  );
};


export default AnalyticsHeader;
