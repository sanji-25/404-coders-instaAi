import { motion } from 'framer-motion';
import { Link } from 'react-router-dom';
import { TrendingUp, Layers, Calendar, BarChart3, User, LogOut } from 'lucide-react';
import ThemeToggle from '@/components/ThemeToggle';

const LandingHeader = ({ user, logout }) => {
  return (
    <motion.header
      initial={{ opacity: 0, y: -20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      className="border-b border-border bg-background/80 backdrop-blur-md sticky top-0 z-50"
    >
      <div className="w-full max-w-[1440px] mx-auto px-4 md:px-8 py-6">
        <div className="flex items-center justify-between">
          <motion.div
            className="flex items-center space-x-3"
            whileHover={{ scale: 1.02 }}
            transition={{ duration: 0.2 }}
          >
            <div className="w-10 h-10 bg-[#002FA7] rounded-sm flex items-center justify-center">
              <TrendingUp className="w-6 h-6 text-white" strokeWidth={2} />
            </div>
            <h1 className="text-2xl font-bold text-foreground" style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }}>
              ThaFam Intelligence
            </h1>
          </motion.div>
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.3 }}
            className="flex items-center space-x-4"
          >
            <Link to="/batch">
              <motion.button
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                className="flex items-center space-x-2 px-4 py-2 bg-background border border-border text-[#002FA7] dark:text-[#4D8AFF] rounded-sm hover:bg-muted transition-colors"
                data-testid="batch-nav-button"
              >
                <Layers className="w-4 h-4" />
                <span className="text-sm font-semibold">Batch</span>
              </motion.button>
            </Link>
            <Link to="/scheduled-jobs">
              <motion.button
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                className="flex items-center space-x-2 px-4 py-2 bg-background border border-border text-[#002FA7] dark:text-[#4D8AFF] rounded-sm hover:bg-muted transition-colors"
                data-testid="scheduled-nav-button"
              >
                <Calendar className="w-4 h-4" />
                <span className="text-sm font-semibold">Scheduled</span>
              </motion.button>
            </Link>
            <Link to="/analytics">
              <motion.button
                whileHover={{ scale: 1.05 }}
                whileTap={{ scale: 0.95 }}
                className="flex items-center space-x-2 px-4 py-2 bg-[#002FA7] text-white rounded-sm hover:bg-[#001F75] transition-colors"
                data-testid="analytics-nav-button"
              >
                <BarChart3 className="w-4 h-4" />
                <span className="text-sm font-semibold">Analytics</span>
              </motion.button>
            </Link>
            
            <ThemeToggle />

            {user && (
              <div className="flex items-center space-x-3 pl-4 border-l border-border">
                <div className="flex items-center space-x-2">
                  <User className="w-4 h-4 text-muted-foreground" />
                  <span className="text-sm text-muted-foreground">{user.name}</span>
                </div>
                <motion.button
                  whileHover={{ scale: 1.05 }}
                  whileTap={{ scale: 0.95 }}
                  onClick={logout}
                  className="flex items-center space-x-2 px-3 py-2 bg-muted text-muted-foreground rounded-sm hover:bg-accent transition-colors"
                  data-testid="logout-button"
                >
                  <LogOut className="w-4 h-4" />
                  <span className="text-sm font-semibold">Logout</span>
                </motion.button>
              </div>
            )}
          </motion.div>
        </div>
      </div>
    </motion.header>
  );
};

export default LandingHeader;
