import { motion } from 'framer-motion';
import { Target, Zap, TrendingUp } from 'lucide-react';

const fadeInUp = {
  initial: { opacity: 0, y: 30 },
  whileInView: { opacity: 1, y: 0 },
  viewport: { once: true, margin: '-50px' },
  transition: { duration: 0.6, ease: 'easeOut' }
};

const FeaturesSection = () => {
  const features = [
    {
      title: "Strategic Classification",
      description: "Instantly distinguish between B2B Service Providers and B2C Retail Brands, optimized for your outreach strategy.",
      icon: Target,
      color: "text-[#002FA7]"
    },
    {
      title: "CRM Intelligence",
      description: "Generate structured business data including service tags, target audience, and content themes directly from social footprints.",
      icon: Zap,
      color: "text-[#FFD600]"
    },
    {
      title: "Market Gap Analysis",
      description: "Compare competitor profiles to identify untapped market opportunities and content strategies for your lead acquisition.",
      icon: TrendingUp,
      color: "text-[#00A651]"
    }
  ];

  return (
    <div className="w-full max-w-[1440px] mx-auto px-4 md:px-8 py-24 border-t border-border">
      <div className="grid md:grid-cols-3 gap-12">
        {features.map((feature, i) => (
          <motion.div
            key={feature.title}
            variants={fadeInUp}
            initial="initial"
            whileInView="whileInView"
            viewport={{ once: true }}
            transition={{ delay: i * 0.2 }}
            className="flex flex-col items-center text-center group"
          >
            <div className={`w-16 h-16 bg-muted rounded-2xl flex items-center justify-center mb-6 border border-border group-hover:bg-primary/5 transition-colors duration-500`}>
              <feature.icon className={`w-8 h-8 ${feature.color}`} strokeWidth={1.5} />
            </div>
            <h3 className="text-xl font-bold text-foreground mb-4" style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }}>
              {feature.title}
            </h3>
            <p className="text-muted-foreground leading-relaxed" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
              {feature.description}
            </p>
          </motion.div>
        ))}
      </div>
    </div>
  );
};

export default FeaturesSection;
