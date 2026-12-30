import { motion } from 'framer-motion';
import { Briefcase, Target, ShieldCheck } from 'lucide-react';

const FADE_IN_UP = {
  initial: { opacity: 0, y: 30 },
  whileInView: { opacity: 1, y: 0 },
  viewport: { once: true, margin: '-50px' },
  transition: { duration: 0.5, ease: 'easeOut' }
};

const CRMIntelligenceCard = ({ analysis }) => {
  if (!analysis.crm_lead_score) return null;
  
  const leadScoreColor = analysis.crm_lead_score >= 80 ? '#00A651' : analysis.crm_lead_score >= 50 ? '#FFD600' : '#FF3B30';
  const leadQualityLabel = analysis.crm_lead_score >= 80 ? 'Gold Tier B2B Prospect' : analysis.crm_lead_score >= 50 ? 'Market Entry Candidate' : 'Low Intent / Maintenance';

  return (
    <motion.div {...FADE_IN_UP} className="border border-border bg-card p-8 mb-6 hover:shadow-xl transition-shadow duration-500 overflow-hidden relative" data-testid="crm-intelligence-card">
      <div className="absolute top-0 right-0 p-4 opacity-5">
        <Briefcase className="w-32 h-32" />
      </div>
      
      <div className="flex flex-col md:flex-row gap-8 items-center md:items-start">
        <div className="flex-shrink-0 text-center">
          <p className="text-[10px] tracking-[0.3em] uppercase font-bold text-muted-foreground mb-4">Strategic Lead Score</p>
          <div className="relative inline-flex items-center justify-center">
            <svg className="w-28 h-28 transform -rotate-90">
              <circle cx="56" cy="56" r="50" stroke="currentColor" strokeWidth="6" fill="transparent" className="text-muted/20" />
              <motion.circle
                initial={{ strokeDasharray: "0 314" }}
                animate={{ strokeDasharray: `${(analysis.crm_lead_score / 100) * 314} 314` }}
                transition={{ duration: 2, ease: "easeOut" }}
                cx="56" cy="56" r="50" stroke={leadScoreColor} strokeWidth="6" fill="transparent" strokeLinecap="round"
              />
            </svg>
            <span className="absolute text-3xl font-bold text-foreground">{analysis.crm_lead_score}</span>
          </div>
          <div className={`mt-4 px-3 py-1 inline-block rounded-sm text-[10px] font-bold uppercase tracking-wider bg-muted text-foreground border border-border`}>
            {leadQualityLabel}
          </div>
        </div>

        <div className="flex-1 space-y-6">
          <div>
            <div className="flex items-center space-x-2 mb-2">
              <Target className="w-4 h-4 text-[#002FA7]" />
              <h4 className="text-sm font-bold uppercase tracking-wider text-muted-foreground">Market Opportunity</h4>
            </div>
            <p className="text-lg font-medium text-foreground leading-relaxed" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
              {analysis.market_opportunity}
            </p>
          </div>

          <div>
            <div className="flex items-center space-x-2 mb-3">
              <ShieldCheck className="w-4 h-4 text-[#00A651]" />
              <h4 className="text-sm font-bold uppercase tracking-wider text-muted-foreground">Strategic Intent & Next Steps</h4>
            </div>
            <div className="grid sm:grid-cols-2 gap-3">
              {(analysis.strategic_next_steps || []).map((step, i) => (
                <div key={`strategic-step-${i}`} className="flex items-start space-x-3 p-3 bg-muted/30 rounded-sm border border-border/50">
                  <div className="w-5 h-5 bg-[#002FA7] rounded-full flex items-center justify-center text-[10px] text-white font-bold flex-shrink-0 mt-0.5">
                    {i + 1}
                  </div>
                  <span className="text-xs text-foreground leading-tight font-medium">{step}</span>
                </div>
              ))}
            </div>
          </div>
        </div>
      </div>
    </motion.div>
  );
};

export default CRMIntelligenceCard;
