import { motion } from 'framer-motion';

const FADE_IN_UP = {
  initial: { opacity: 0, y: 30 },
  whileInView: { opacity: 1, y: 0 },
  viewport: { once: true, margin: '-50px' },
  transition: { duration: 0.5, ease: 'easeOut' }
};

const RecommendationsCard = ({ recommendations }) => {
  if (!recommendations || recommendations.length === 0) return null;
  
  return (
    <motion.div {...FADE_IN_UP} className="border border-[#002FA7] bg-card p-8" data-testid="recommendations-card">
      <h3 className="text-2xl font-bold text-foreground mb-6 pb-4 border-b border-border" style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }}>
        Actionable Recommendations
      </h3>
      <div className="grid md:grid-cols-2 gap-4">
        {recommendations.map((recommendation, index) => (
          <motion.div key={recommendation} initial={{ opacity: 0, x: -20 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: index * 0.1 }} whileHover={{ scale: 1.02, x: 5 }} className="flex items-start space-x-3 p-4 bg-muted border border-border rounded-sm" data-testid={`recommendation-${index}`}>
            <div className="w-6 h-6 bg-[#002FA7] rounded-full flex items-center justify-center flex-shrink-0 text-white text-xs font-bold">{index + 1}</div>
            <p className="text-sm text-foreground leading-relaxed" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>{recommendation}</p>
          </motion.div>
        ))}
      </div>
    </motion.div>
  );
};

export default RecommendationsCard;
