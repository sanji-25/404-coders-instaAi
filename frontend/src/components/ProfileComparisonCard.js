import { motion } from 'framer-motion';

const ProfileComparisonCard = ({ analysis, profileNum, avatarUrl }) => {
  const categoryColor = analysis.category === 'B2B' ? 'bg-[#002FA7]' : 'bg-[#FFD600]';
  const categoryTextColor = analysis.category === 'B2B' ? 'text-white' : 'text-foreground';
  const interestLevelColor = {
    'High': 'bg-[#00A651]',
    'Medium': 'bg-[#FFD600]',
    'Low': 'bg-[#4B5563]'
  }[analysis.interest_level] || 'bg-[#4B5563]';
  
  const scoreColor = analysis.business_score >= 7 ? '#00A651' : analysis.business_score >= 5 ? '#FFD600' : '#FF3B30';

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5 }}
      whileHover={{ y: -5 }}
      className="border border-border bg-white hover:shadow-lg transition-all duration-300"
      data-testid={`profile-${profileNum}-card`}
    >
      <div className="p-6 border-b border-border bg-muted">
        <div className="flex items-center space-x-4 mb-3">
          <img
            src={avatarUrl}
            alt={`Profile ${profileNum}`}
            className="w-16 h-16 rounded-sm object-cover border border-border"
            data-testid={`profile-${profileNum}-avatar`}
          />
          <div className="flex-1">
            <h3 className="text-xl font-bold text-foreground mb-2" style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }} data-testid={`profile-${profileNum}-name`}>
              {analysis.business_name}
            </h3>
            <div className="flex items-center space-x-2">
              <div className={`px-3 py-1 ${categoryColor} ${categoryTextColor} rounded-sm font-bold text-xs`} data-testid={`profile-${profileNum}-category`}>
                {analysis.category}
              </div>
              <span className="text-xs text-muted-foreground" data-testid={`profile-${profileNum}-followers`}>
                {analysis.followers_count} followers
              </span>
            </div>
          </div>
        </div>
      </div>

      <div className="p-6 space-y-6">
        <div className="flex items-center justify-between">
          <div className="flex-1">
            <p className="text-xs tracking-[0.2em] uppercase font-bold text-muted-foreground mb-2" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
              Business Score
            </p>
            <div className={`inline-block px-4 py-2 rounded-sm font-bold text-2xl`} style={{ backgroundColor: scoreColor, color: 'white' }} data-testid={`profile-${profileNum}-score`}>
              {analysis.business_score}/10
            </div>
          </div>
          <div className="flex flex-col items-end">
            <div className={`px-3 py-2 ${interestLevelColor} text-white rounded-sm font-bold text-sm mb-2`} data-testid={`profile-${profileNum}-interest`}>
              {analysis.interest_level} Intent
            </div>
            {analysis.crm_lead_score && (
              <div className="text-right">
                <p className="text-[10px] uppercase font-bold text-muted-foreground">Lead Score</p>
                <span className="text-sm font-extrabold text-[#002FA7]">
                  {analysis.crm_lead_score}
                </span>
              </div>
            )}
          </div>
        </div>
        
        {analysis.business_description && (
          <div className="bg-muted/30 p-3 rounded-sm border-l-2 border-[#002FA7]">
            <p className="text-[10px] uppercase tracking-wider text-muted-foreground font-bold mb-1">Context</p>
            <p className="text-xs text-foreground italic line-clamp-3">{analysis.business_description}</p>
          </div>
        )}

        <div>
          <p className="text-xs tracking-[0.2em] uppercase font-bold text-muted-foreground mb-2" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
            Target Audience
          </p>
          <p className="text-sm text-foreground" data-testid={`profile-${profileNum}-audience`}>
            {analysis.target_audience}
          </p>
        </div>

        <div>
          <p className="text-xs tracking-[0.2em] uppercase font-bold text-muted-foreground mb-2" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
            Services
          </p>
          <div className="flex flex-wrap gap-2">
            {analysis.service_tags.map((tag, index) => (
              <div
                key={tag.name}
                className="px-2 py-1 bg-muted border border-border rounded-sm text-xs font-medium text-foreground"
                data-testid={`profile-${profileNum}-service-${index}`}
              >
                {tag.name}
              </div>
            ))}
          </div>
        </div>

        <div>
          <p className="text-xs tracking-[0.2em] uppercase font-bold text-muted-foreground mb-2" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
            Content Themes
          </p>
          <div className="flex flex-wrap gap-2">
            {analysis.content_themes.map((theme, index) => (
              <div
                key={theme}
                className="px-2 py-1 bg-[#002FA7] text-white rounded-sm text-xs font-medium"
                data-testid={`profile-${profileNum}-theme-${index}`}
              >
                {theme}
              </div>
            ))}
          </div>
        </div>
      </div>
    </motion.div>
  );
};

export default ProfileComparisonCard;
