import { motion } from 'framer-motion';
import { Sparkles, Target, Zap, TrendingUp } from 'lucide-react';
import { Label } from '@/components/ui/label';
import { Switch } from '@/components/ui/switch';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { Button } from '@/components/ui/button';
import { ArrowRight } from 'lucide-react';

const fadeInUp = {
  initial: { opacity: 0, y: 30 },
  animate: { opacity: 1, y: 0 },
  transition: { duration: 0.6, ease: 'easeOut' }
};

const staggerChildren = {
  animate: {
    transition: {
      staggerChildren: 0.1
    }
  }
};

const HeroSection = ({ 
  comparisonMode, 
  setComparisonMode, 
  profile1Url, 
  setProfile1Url,
  profile1Bio,
  setProfile1Bio,
  profile1Captions,
  setProfile1Captions,
  profile2Url,
  setProfile2Url,
  profile2Bio,
  setProfile2Bio,
  profile2Captions,
  setProfile2Captions,
  handleAnalyze
}) => {
  return (
    <div className="relative w-full max-w-[1440px] mx-auto px-4 md:px-8 py-16">
      <motion.div
        className="max-w-3xl mx-auto text-center mb-12"
        variants={staggerChildren}
        initial="initial"
        animate="animate"
      >
        <motion.div
          variants={fadeInUp}
          className="inline-flex items-center space-x-2 px-4 py-2 bg-[#002FA7]/10 border border-[#002FA7]/20 rounded-full mb-6"
        >
          <Sparkles className="w-4 h-4 text-[#002FA7] dark:text-[#4D8AFF]" />
          <span className="text-sm font-semibold text-[#002FA7] dark:text-[#4D8AFF]" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
            AI-Powered Business Intelligence
          </span>
        </motion.div>

        <motion.h2
          variants={fadeInUp}
          className="text-4xl sm:text-5xl tracking-tight font-bold text-foreground mb-4"
          style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }}
        >
          Transform Instagram Profiles Into
          <span className="block mt-2 bg-gradient-to-r from-[#002FA7] to-[#0052FF] bg-clip-text text-transparent">
            CRM-Ready Leads
          </span>
        </motion.h2>

        <motion.p
          variants={fadeInUp}
          className="text-base leading-relaxed text-muted-foreground mb-8"
          style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}
        >
          Solve the manual analysis bottleneck with AI-powered business intelligence. Classify B2B vs B2C, extract service offerings, and generate actionable lead scoring in seconds.
        </motion.p>

        {/* Feature Pills */}
        <motion.div
          variants={staggerChildren}
          className="flex flex-wrap justify-center gap-3 mb-12"
        >
          {[
            { icon: Target, label: 'Smart Classification' },
            { icon: Zap, label: 'Lead Scoring' },
            { icon: TrendingUp, label: 'Market Gap Analysis' }
          ].map((feature) => (
            <motion.div
              key={feature.label}
              variants={fadeInUp}
              whileHover={{ scale: 1.05, y: -2 }}
              className="inline-flex items-center space-x-2 px-4 py-2 bg-muted border border-border rounded-sm cursor-default"
            >
              <feature.icon className="w-4 h-4 text-[#002FA7] dark:text-[#4D8AFF]" strokeWidth={1.5} />
              <span className="text-sm font-medium text-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
                {feature.label}
              </span>
            </motion.div>
          ))}
        </motion.div>
      </motion.div>

      {/* Main Input Form */}
      <motion.div
        initial={{ opacity: 0, y: 40 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.7, delay: 0.3 }}
        className="max-w-4xl mx-auto"
      >
        {/* Comparison Mode Toggle */}
        <motion.div
          whileHover={{ scale: 1.01 }}
          className="flex items-center justify-center space-x-3 mb-8 p-4 bg-muted border border-border rounded-sm"
        >
          <Label htmlFor="comparison-mode" className="text-sm font-medium text-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
            Single Profile Analysis
          </Label>
          <Switch
            id="comparison-mode"
            checked={comparisonMode}
            onCheckedChange={setComparisonMode}
            data-testid="comparison-mode-toggle"
          />
          <Label htmlFor="comparison-mode" className="text-sm font-medium text-[#002FA7] dark:text-[#4D8AFF]" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
            Competitor Comparison Mode
          </Label>
        </motion.div>

        {/* Input Grid */}
        <motion.div
          className={`grid ${comparisonMode ? 'md:grid-cols-2' : 'grid-cols-1'} gap-6`}
          layout
          transition={{ duration: 0.4 }}
        >
          {/* Profile 1 */}
          <motion.div
            layout
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.5 }}
            className="border border-border p-6 bg-card hover:shadow-lg transition-shadow duration-300"
          >
            <div className="mb-4 pb-3 border-b border-border">
              <h3 className="text-xl sm:text-2xl tracking-tight font-medium text-foreground" style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }}>
                {comparisonMode ? 'Profile 1' : 'Instagram Profile'}
              </h3>
            </div>

            <div className="space-y-4">
              <div>
                <Label htmlFor="profile1-url" className="text-sm font-medium text-foreground mb-2 block" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
                  Instagram URL
                </Label>
                <Input
                  id="profile1-url"
                  type="text"
                  placeholder="https://instagram.com/username"
                  value={profile1Url}
                  onChange={(e) => setProfile1Url(e.target.value)}
                  className="rounded-sm"
                  data-testid="profile1-url-input"
                />
              </div>

              <div>
                <Label htmlFor="profile1-bio" className="text-sm font-medium text-foreground mb-2 block" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
                  Bio (Manual Enrichment)
                </Label>
                <Textarea
                  id="profile1-bio"
                  placeholder="Paste profile bio for enhanced analysis..."
                  value={profile1Bio}
                  onChange={(e) => setProfile1Bio(e.target.value)}
                  className="rounded-sm min-h-[80px]"
                  data-testid="profile1-bio-input"
                />
              </div>

              <div>
                <Label htmlFor="profile1-captions" className="text-sm font-medium text-foreground mb-2 block" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
                  Captions Samples
                </Label>
                <Textarea
                  id="profile1-captions"
                  placeholder="Paste recent captions or posts..."
                  value={profile1Captions}
                  onChange={(e) => setProfile1Captions(e.target.value)}
                  className="rounded-sm min-h-[80px]"
                  data-testid="profile1-captions-input"
                />
              </div>
            </div>
          </motion.div>

          {/* Profile 2 (Comparison Mode Only) */}
          {comparisonMode && (
            <motion.div
              layout
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ duration: 0.5 }}
              className="border border-border p-6 bg-card hover:shadow-lg transition-shadow duration-300"
            >
              <div className="mb-4 pb-3 border-b border-border">
                <h3 className="text-xl sm:text-2xl tracking-tight font-medium text-foreground" style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }}>
                  Profile 2 (Competitor)
                </h3>
              </div>

              <div className="space-y-4">
                <div>
                  <Label htmlFor="profile2-url" className="text-sm font-medium text-foreground mb-2 block" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
                    Instagram URL
                  </Label>
                  <Input
                    id="profile2-url"
                    type="text"
                    placeholder="https://instagram.com/competitor"
                    value={profile2Url}
                    onChange={(e) => setProfile2Url(e.target.value)}
                    className="rounded-sm"
                    data-testid="profile2-url-input"
                  />
                </div>

                <div>
                  <Label htmlFor="profile2-bio" className="text-sm font-medium text-foreground mb-2 block" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
                    Bio (Manual Enrichment)
                  </Label>
                  <Textarea
                    id="profile2-bio"
                    placeholder="Paste competitor bio..."
                    value={profile2Bio}
                    onChange={(e) => setProfile2Bio(e.target.value)}
                    className="rounded-sm min-h-[80px]"
                    data-testid="profile2-bio-input"
                  />
                </div>

                <div>
                  <Label htmlFor="profile2-captions" className="text-sm font-medium text-foreground mb-2 block" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
                    Captions Samples
                  </Label>
                  <Textarea
                    id="profile2-captions"
                    placeholder="Paste recent captions..."
                    value={profile2Captions}
                    onChange={(e) => setProfile2Captions(e.target.value)}
                    className="rounded-sm min-h-[80px]"
                    data-testid="profile2-captions-input"
                  />
                </div>
              </div>
            </motion.div>
          )}
        </motion.div>

        {/* Action Button */}
        <motion.div
          className="mt-8 flex justify-center"
          whileHover={{ scale: 1.02 }}
          whileTap={{ scale: 0.98 }}
        >
          <Button
            onClick={handleAnalyze}
            disabled={!profile1Url.trim() || (comparisonMode && !profile2Url.trim())}
            className="w-full md:w-auto px-12 py-8 text-lg font-bold bg-[#002FA7] hover:bg-[#001F75] text-white rounded-sm group transition-all duration-300"
            data-testid="analyze-button"
          >
            {comparisonMode ? 'Execute Market Gap Analysis' : 'Generate Full Business Intelligence Report'}
            <ArrowRight className="ml-3 w-6 h-6 group-hover:translate-x-1 transition-transform" />
          </Button>
        </motion.div>
      </motion.div>
    </div>
  );
};

export default HeroSection;
