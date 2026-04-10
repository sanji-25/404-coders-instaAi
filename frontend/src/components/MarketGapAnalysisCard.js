const MarketGapAnalysisCard = ({ marketGapAnalysis }) => {
  if (!marketGapAnalysis) return null;

  return (
    <>
      <div className="grid md:grid-cols-3 gap-6">
        {/* Unique to Profile 1 */}
        <div className="border-r border-border pr-6" data-testid="unique-profile1">
          <p className="text-xs tracking-[0.2em] uppercase font-bold text-[#002FA7] mb-3" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
            Unique to Profile 1
          </p>
          <ul className="space-y-2">
            {marketGapAnalysis.unique_to_profile1.length > 0 ? (
              marketGapAnalysis.unique_to_profile1.map((item) => (
                <li key={item} className="flex items-start space-x-2">
                  <span className="w-1.5 h-1.5 bg-[#002FA7] rounded-full mt-2"></span>
                  <span className="text-sm text-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>{item}</span>
                </li>
              ))
            ) : (
              <li className="text-sm text-muted-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>None identified</li>
            )}
          </ul>
        </div>

        {/* Shared Services */}
        <div className="border-r border-border pr-6" data-testid="shared-services">
          <p className="text-xs tracking-[0.2em] uppercase font-bold text-[#00A651] mb-3" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
            Shared Services
          </p>
          <ul className="space-y-2">
            {marketGapAnalysis.shared_services.length > 0 ? (
              marketGapAnalysis.shared_services.map((item) => (
                <li key={item} className="flex items-start space-x-2">
                  <span className="w-1.5 h-1.5 bg-[#00A651] rounded-full mt-2"></span>
                  <span className="text-sm text-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>{item}</span>
                </li>
              ))
            ) : (
              <li className="text-sm text-muted-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>None identified</li>
            )}
          </ul>
        </div>

        {/* Unique to Profile 2 */}
        <div data-testid="unique-profile2">
          <p className="text-xs tracking-[0.2em] uppercase font-bold text-[#FFD600] mb-3" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
            Unique to Profile 2
          </p>
          <ul className="space-y-2">
            {marketGapAnalysis.unique_to_profile2.length > 0 ? (
              marketGapAnalysis.unique_to_profile2.map((item) => (
                <li key={item} className="flex items-start space-x-2">
                  <span className="w-1.5 h-1.5 bg-[#FFD600] rounded-full mt-2"></span>
                  <span className="text-sm text-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>{item}</span>
                </li>
              ))
            ) : (
              <li className="text-sm text-muted-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>None identified</li>
            )}
          </ul>
        </div>
      </div>

      {/* Competitive Advantages */}
      <div className="grid md:grid-cols-2 gap-6 mt-8 pt-6 border-t border-border">
        <div className="p-4 bg-muted border border-border rounded-sm" data-testid="competitive-advantage-1">
          <p className="text-xs tracking-[0.2em] uppercase font-bold text-muted-foreground mb-2" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
            Profile 1 Advantage
          </p>
          <p className="text-sm text-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
            {marketGapAnalysis.competitive_advantage_1}
          </p>
        </div>
        <div className="p-4 bg-muted border border-border rounded-sm" data-testid="competitive-advantage-2">
          <p className="text-xs tracking-[0.2em] uppercase font-bold text-muted-foreground mb-2" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
            Profile 2 Advantage
          </p>
          <p className="text-sm text-foreground" style={{ fontFamily: 'IBM Plex Sans, sans-serif' }}>
            {marketGapAnalysis.competitive_advantage_2}
          </p>
        </div>
      </div>
    </>
  );
};

export default MarketGapAnalysisCard;
