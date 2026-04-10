import { motion } from 'framer-motion';
import { Users } from 'lucide-react';

const FADE_IN_UP_SIMPLE = {
  initial: { opacity: 0, y: 20 },
  animate: { opacity: 1, y: 0 },
  transition: { duration: 0.5 }
};

const ExecutiveSummaryCard = ({ analysis }) => {
  if (!analysis) return null;

  const categoryColor = analysis.category === 'B2B' ? 'bg-[#002FA7]' : 'bg-[#FFD600]';
  const categoryTextColor = analysis.category === 'B2B' ? 'text-white' : 'text-[#0A0C10]';
  const scoreColor = analysis.business_score >= 7 ? '#00A651' : analysis.business_score >= 5 ? '#FFD600' : '#FF3B30';
  const interestBadgeColor = {
    'High': 'bg-[#00A651] text-white',
    'Medium': 'bg-[#FFD600] text-[#0A0C10]',
    'Low': 'bg-[#4B5563] text-white'
  }[analysis.interest_level] || 'bg-[#4B5563] text-white';

  return (
    <motion.div
      {...FADE_IN_UP_SIMPLE}
      className="border border-border bg-card p-8 mb-6 hover:shadow-lg transition-shadow duration-300"
      data-testid="executive-summary"
    >
      <div className="flex items-start justify-between mb-6">
        <div className="flex-1">
          <div className="flex items-center space-x-4 mb-4">
            {/* Profile Picture */}
            {analysis.profile_picture_url ? (
              <motion.img
                initial={{ opacity: 0, scale: 0.8 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: 0.2 }}
                src={analysis.profile_picture_url}
                alt={analysis.business_name}
                className="w-16 h-16 rounded-full object-cover border-2 border-[#002FA7]"
                data-testid="profile-picture"
                onError={(e) => { e.target.style.display = 'none'; }}
              />
            ) : (
              <motion.div
                initial={{ opacity: 0, scale: 0.8 }}
                animate={{ opacity: 1, scale: 1 }}
                transition={{ delay: 0.2 }}
                className="w-16 h-16 rounded-full bg-[#002FA7] flex items-center justify-center flex-shrink-0"
                data-testid="profile-picture-fallback"
              >
                <span className="text-white text-xl font-bold">
                  {analysis.business_name?.charAt(0)?.toUpperCase() || 'B'}
                </span>
              </motion.div>
            )}
            <div>
              <div className="flex items-center space-x-3 mb-1">
                <motion.h2
                  initial={{ opacity: 0, x: -20 }}
                  animate={{ opacity: 1, x: 0 }}
                  transition={{ delay: 0.2 }}
                  className="text-3xl font-bold text-foreground"
                  style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }}
                  data-testid="business-name"
                >
                  {analysis.business_name}
                </motion.h2>
                <motion.div
                  initial={{ opacity: 0, scale: 0.8 }}
                  animate={{ opacity: 1, scale: 1 }}
                  transition={{ delay: 0.3 }}
                  className={`px-3 py-1 ${categoryColor} ${categoryTextColor} rounded-sm font-bold text-sm`}
                  data-testid="category-badge"
                >
                  {analysis.category}
                </motion.div>
                <motion.div
                  initial={{ opacity: 0, scale: 0.8 }}
                  animate={{ opacity: 1, scale: 1 }}
                  transition={{ delay: 0.4 }}
                  className={`px-3 py-1 ${interestBadgeColor} rounded-sm font-bold text-sm`}
                  data-testid="interest-badge"
                >
                  {analysis.interest_level} Intent
                </motion.div>
              </div>
              <motion.p
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: 0.5 }}
                className="text-sm text-muted-foreground break-all"
                style={{ fontFamily: 'IBM Plex Mono, monospace' }}
                data-testid="profile-url"
              >
                {analysis.url}
              </motion.p>
            </div>
          </div>
            <div className="flex items-center space-x-4 mt-2">
              <div className="flex items-center space-x-2 text-muted-foreground">
                <Users className="w-4 h-4" strokeWidth={1.5} />
                <span className="text-sm font-semibold" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }} data-testid="followers-count">
                  {analysis.followers_count} followers
                </span>
              </div>
              {analysis.lead_source && (
                <div className="px-2 py-1 bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-100 rounded-sm text-xs font-bold flex items-center shadow-sm">
                  Lead Source: {analysis.lead_source}
                </div>
              )}
              {analysis.website_verification && analysis.website_verification !== 'Unverified' && (
                <div className="px-2 py-1 bg-[#002FA7] text-white rounded-sm text-xs font-bold flex items-center shadow-sm">
                  <span className="mr-1">✓</span> {analysis.website_verification}
                </div>
              )}
            </div>
            {analysis.business_description && (
              <motion.div
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: 0.7 }}
                className="mt-4 p-4 bg-muted/50 border-l-4 border-[#002FA7] rounded-r-md"
              >
                <p className="text-xs uppercase tracking-wider text-muted-foreground font-bold mb-1">Business Description</p>
                <p className="text-sm text-foreground italic">{analysis.business_description}</p>
              </motion.div>
            )}
        </div>
        
        {/* Business Score */}
        <motion.div
          initial={{ opacity: 0, scale: 0.8 }}
          animate={{ opacity: 1, scale: 1 }}
          transition={{ delay: 0.7, type: 'spring', stiffness: 100 }}
          className="text-center border-l border-border pl-8"
          data-testid="business-score-section"
        >
          <p className="text-xs tracking-[0.2em] uppercase font-bold text-muted-foreground mb-2" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
            Business Score
          </p>
          <div className="relative inline-block">
            <svg className="w-32 h-32" viewBox="0 0 120 120">
              <circle cx="60" cy="60" r="50" fill="none" stroke="hsl(var(--border))" strokeWidth="8" />
              <motion.circle
                initial={{ strokeDasharray: '0 314' }}
                animate={{ strokeDasharray: `${(analysis.business_score / 10) * 314} 314` }}
                transition={{ duration: 1.5, ease: 'easeOut', delay: 0.8 }}
                cx="60" cy="60" r="50" fill="none" stroke={scoreColor} strokeWidth="8" strokeLinecap="round" transform="rotate(-90 60 60)"
              />
            </svg>
            <motion.div
              initial={{ opacity: 0, scale: 0 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: 1, type: 'spring', stiffness: 200 }}
              className="absolute inset-0 flex flex-col items-center justify-center"
            >
              <span className="text-4xl font-bold text-foreground" data-testid="business-score">{analysis.business_score}</span>
              <span className="text-sm text-muted-foreground">/10</span>
            </motion.div>
          </div>
        </motion.div>
      </div>
    </motion.div>
  );
};

export default ExecutiveSummaryCard;
