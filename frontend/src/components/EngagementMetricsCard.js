import { motion } from 'framer-motion';
import { Activity, ThumbsUp, MessageCircle, Eye, TrendingUp } from 'lucide-react';

const FADE_IN_UP = {
  initial: { opacity: 0, y: 30 },
  whileInView: { opacity: 1, y: 0 },
  viewport: { once: true, margin: '-50px' },
  transition: { duration: 0.5, ease: 'easeOut' }
};

const EngagementMetricsCard = ({ metrics }) => {
  if (!metrics) return null;
  
  return (
    <motion.div {...FADE_IN_UP} whileHover={{ y: -3 }} className="border border-border p-6 bg-card mb-6 hover:shadow-lg transition-all duration-300" data-testid="engagement-metrics-card">
      <div className="flex items-center space-x-2 mb-6">
        <Activity className="w-5 h-5 text-[#002FA7] dark:text-[#4D8AFF]" strokeWidth={1.5} />
        <h3 className="text-xl font-bold text-foreground" style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }}>Engagement Metrics</h3>
        <span className="px-2 py-1 bg-muted text-xs text-muted-foreground rounded-sm">Based on {metrics.post_count} posts</span>
      </div>
      <div className="grid md:grid-cols-4 gap-6">
        <motion.div initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: 0.1 }} className="text-center p-4 bg-muted border border-border rounded-sm">
          <ThumbsUp className="w-8 h-8 text-[#FF3B30] mx-auto mb-3" strokeWidth={1.5} />
          <p className="text-2xl font-bold text-foreground mb-1">{metrics.avg_likes.toLocaleString()}</p>
          <p className="text-xs text-muted-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>Avg Likes</p>
          <p className="text-xs text-muted-foreground mt-1">Total: {metrics.total_likes.toLocaleString()}</p>
        </motion.div>
        <motion.div initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: 0.2 }} className="text-center p-4 bg-muted border border-border rounded-sm">
          <MessageCircle className="w-8 h-8 text-[#002FA7] dark:text-[#4D8AFF] mx-auto mb-3" strokeWidth={1.5} />
          <p className="text-2xl font-bold text-foreground mb-1">{metrics.avg_comments.toLocaleString()}</p>
          <p className="text-xs text-muted-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>Avg Comments</p>
          <p className="text-xs text-muted-foreground mt-1">Total: {metrics.total_comments.toLocaleString()}</p>
        </motion.div>
        <motion.div initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: 0.3 }} className="text-center p-4 bg-muted border border-border rounded-sm">
          <Eye className="w-8 h-8 text-[#FFD600] mx-auto mb-3" strokeWidth={1.5} />
          <p className="text-2xl font-bold text-foreground mb-1">{metrics.avg_video_views.toLocaleString()}</p>
          <p className="text-xs text-muted-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>Avg Video Views</p>
        </motion.div>
        <motion.div initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: 0.4 }} className="text-center p-4 bg-gradient-to-br from-[#002FA7] to-[#0052FF] rounded-sm">
          <TrendingUp className="w-8 h-8 text-white mx-auto mb-3" strokeWidth={1.5} />
          <p className="text-2xl font-bold text-white mb-1">{metrics.engagement_rate}%</p>
          <p className="text-xs text-white" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>Engagement Rate</p>
          <p className="text-xs text-white/80 mt-1">
            {metrics.engagement_rate >= 3 ? 'Excellent' : metrics.engagement_rate >= 1 ? 'Good' : 'Needs Work'}
          </p>
        </motion.div>
      </div>
    </motion.div>
  );
};

export default EngagementMetricsCard;
