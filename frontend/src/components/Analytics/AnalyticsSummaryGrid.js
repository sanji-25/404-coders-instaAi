import { motion } from 'framer-motion';
import { Activity, Users, Target, BarChart3 } from 'lucide-react';

const fadeInUp = {
  initial: { opacity: 0, y: 30 },
  animate: { opacity: 1, y: 0 },
  transition: { duration: 0.6, ease: 'easeOut' }
};

const AnalyticsSummaryGrid = ({ analytics }) => {
  if (!analytics) return null;

  const metrics = [
    {
      label: 'Total Analyses',
      value: analytics.total_count,
      icon: Activity,
      color: 'text-[#002FA7]'
    },
    {
      label: 'B2B Leads identified',
      value: analytics.category_distribution.B2B,
      icon: Target,
      color: 'text-[#002FA7]'
    },
    {
      label: 'B2C Brands',
      value: analytics.category_distribution.B2C,
      icon: Users,
      color: 'text-[#FFD600]'
    },
    {
      label: 'Avg Business Score',
      value: `${analytics.average_score.toFixed(1)}/10`,
      icon: BarChart3,
      color: 'text-[#00A651]'
    }
  ];

  return (
    <div className="grid grid-cols-2 md:grid-cols-4 gap-6 mb-8">
      {metrics.map((metric, i) => (
        <motion.div
          key={metric.label}
          variants={fadeInUp}
          initial="initial"
          animate="animate"
          transition={{ delay: i * 0.1 }}
          className="border border-border p-6 bg-card hover:shadow-lg transition-all duration-300"
        >
          <div className="flex items-center space-x-3 mb-4">
            <metric.icon className={`w-5 h-5 ${metric.color}`} strokeWidth={1.5} />
            <p className="text-xs tracking-[0.2em] uppercase font-bold text-muted-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
              {metric.label}
            </p>
          </div>
          <h3 className="text-3xl font-bold text-foreground" style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }}>
            {metric.value}
          </h3>
        </motion.div>
      ))}
    </div>
  );
};

export default AnalyticsSummaryGrid;
