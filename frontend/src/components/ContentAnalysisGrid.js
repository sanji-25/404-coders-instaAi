import { motion } from 'framer-motion';
import { Target, Users, Star, Tag } from 'lucide-react';

const FADE_IN_UP = {
  initial: { opacity: 0, y: 30 },
  whileInView: { opacity: 1, y: 0 },
  viewport: { once: true, margin: '-50px' },
  transition: { duration: 0.5, ease: 'easeOut' }
};

const ContentAnalysisGrid = ({ analysis }) => {
  return (
    <>
      <div className="grid md:grid-cols-3 gap-6 mb-6">
        {/* Identified Services */}
        <motion.div {...FADE_IN_UP} whileHover={{ y: -5 }} className="border border-border p-6 bg-card hover:shadow-lg transition-all duration-300" data-testid="services-card">
          <div className="flex items-center space-x-2 mb-4">
            <Target className="w-5 h-5 text-[#002FA7] dark:text-[#4D8AFF]" strokeWidth={1.5} />
            <p className="text-xs tracking-[0.2em] uppercase font-bold text-muted-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>Identified Services</p>
          </div>
          <div className="space-y-2">
            {analysis.service_tags.map((tag, index) => (
              <motion.div key={tag.name} initial={{ opacity: 0, x: -10 }} animate={{ opacity: 1, x: 0 }} transition={{ delay: index * 0.1 }} className="flex items-center justify-between" data-testid={`service-tag-${index}`}>
                <span className="text-sm text-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>{tag.name}</span>
                <span className="text-xs px-2 py-1 bg-muted text-muted-foreground rounded-sm">{tag.confidence}</span>
              </motion.div>
            ))}
          </div>
        </motion.div>

        {/* Target Audience */}
        <motion.div {...FADE_IN_UP} whileHover={{ y: -5 }} className="border border-border p-6 bg-card hover:shadow-lg transition-all duration-300" data-testid="target-audience-card">
          <div className="flex items-center space-x-2 mb-4">
            <Users className="w-5 h-5 text-[#002FA7] dark:text-[#4D8AFF]" strokeWidth={1.5} />
            <p className="text-xs tracking-[0.2em] uppercase font-bold text-muted-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>Target Audience</p>
          </div>
          <p className="text-base leading-relaxed text-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }} data-testid="target-audience">{analysis.target_audience}</p>
        </motion.div>

        {/* Content Themes */}
        <motion.div {...FADE_IN_UP} whileHover={{ y: -5 }} className="border border-border p-6 bg-card hover:shadow-lg transition-all duration-300" data-testid="content-themes-card">
          <div className="flex items-center space-x-2 mb-4">
            <Star className="w-5 h-5 text-[#002FA7] dark:text-[#4D8AFF]" strokeWidth={1.5} />
            <p className="text-xs tracking-[0.2em] uppercase font-bold text-muted-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>Content Themes</p>
          </div>
          <div className="flex flex-wrap gap-2">
            {analysis.content_themes.map((theme, index) => (
              <motion.div key={theme} initial={{ opacity: 0, scale: 0.8 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: index * 0.1 }} whileHover={{ scale: 1.05 }} className="px-3 py-1 bg-[#002FA7] text-white rounded-sm text-sm font-medium" data-testid={`content-theme-${index}`}>
                {theme}
              </motion.div>
            ))}
          </div>
        </motion.div>
      </div>

      {/* Keywords/Tags */}
      <motion.div {...FADE_IN_UP} whileHover={{ y: -3 }} className="border border-border p-6 bg-card mb-6 hover:shadow-lg transition-all duration-300" data-testid="keywords-card">
        <div className="flex items-center space-x-2 mb-4">
          <Tag className="w-5 h-5 text-[#002FA7] dark:text-[#4D8AFF]" strokeWidth={1.5} />
          <p className="text-xs tracking-[0.2em] uppercase font-bold text-muted-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>Extracted Keywords</p>
        </div>
        <div className="flex flex-wrap gap-2">
          {analysis.keywords.map((keyword, index) => (
            <motion.div key={keyword} initial={{ opacity: 0, scale: 0.8 }} animate={{ opacity: 1, scale: 1 }} transition={{ delay: index * 0.05 }} whileHover={{ scale: 1.05, y: -2 }} className="px-3 py-2 bg-muted border border-border rounded-sm text-sm text-foreground" data-testid={`keyword-${index}`}>
              {keyword}
            </motion.div>
          ))}
        </div>
      </motion.div>
    </>
  );
};

export default ContentAnalysisGrid;
