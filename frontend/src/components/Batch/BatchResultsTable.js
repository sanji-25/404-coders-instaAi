import { motion } from 'framer-motion';
import { CheckCircle, XCircle } from 'lucide-react';

const BatchResultsTable = ({ results }) => {
  if (!results) return null;

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="space-y-6"
    >
      <div className="border border-border p-6 bg-background">
        <h3 className="text-xl font-bold text-foreground mb-4" style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }}>
          Results Summary
        </h3>
        <div className="grid md:grid-cols-2 gap-4 mb-6">
          <div className="flex items-center space-x-3">
            <CheckCircle className="w-6 h-6 text-[#00A651]" />
            <div>
              <p className="text-2xl font-bold text-foreground">{results.total_processed}</p>
              <p className="text-sm text-[#4B5563]">Successful</p>
            </div>
          </div>
          <div className="flex items-center space-x-3">
            <XCircle className="w-6 h-6 text-[#FF3B30]" />
            <div>
              <p className="text-2xl font-bold text-foreground">{results.total_errors}</p>
              <p className="text-sm text-[#4B5563]">Failed</p>
            </div>
          </div>
        </div>
      </div>

      {results.results.length > 0 && (
        <div className="border border-border bg-background overflow-hidden">
          <div className="p-6 border-b border-border">
            <h3 className="text-xl font-bold text-foreground" style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }}>
              Analyzed Profiles
            </h3>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-muted">
                <tr>
                  <th className="px-6 py-3 text-left text-xs font-bold text-[#4B5563] uppercase">Business</th>
                  <th className="px-6 py-3 text-left text-xs font-bold text-[#4B5563] uppercase">Category</th>
                  <th className="px-6 py-3 text-left text-xs font-bold text-[#4B5563] uppercase">Score</th>
                  <th className="px-6 py-3 text-left text-xs font-bold text-[#4B5563] uppercase">Interest</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#E5E7EB]">
                {results.results.map((analysis, index) => (
                  <motion.tr
                    key={analysis.id || analysis.url || `batch-${index}`}
                    initial={{ opacity: 0, x: -20 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: index * 0.05 }}
                    className="hover:bg-muted"
                  >
                    <td className="px-6 py-4 text-sm font-medium text-foreground">{analysis.business_name}</td>
                    <td className="px-6 py-4">
                      <span className={`px-2 py-1 text-xs font-bold rounded-sm ${
                        analysis.category === 'B2B' ? 'bg-[#002FA7] text-white' : 'bg-[#FFD600] text-foreground'
                      }`}>
                        {analysis.category}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-sm text-foreground">{analysis.business_score}/10</td>
                    <td className="px-6 py-4">
                      <span className={`px-2 py-1 text-xs font-bold rounded-sm ${
                        analysis.interest_level === 'High' ? 'bg-[#00A651] text-white' :
                        analysis.interest_level === 'Medium' ? 'bg-[#FFD600] text-foreground' :
                        'bg-[#4B5563] text-white'
                      }`}>
                        {analysis.interest_level}
                      </span>
                    </td>
                  </motion.tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {results.errors.length > 0 && (
        <div className="border border-[#FF3B30] bg-background p-6">
          <h3 className="text-xl font-bold text-[#FF3B30] mb-4" style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }}>
            Errors
          </h3>
          <div className="space-y-2">
            {results.errors.map((error, index) => (
              <div key={error.url || `err-${index}`} className="text-sm text-[#4B5563] p-3 bg-muted rounded-sm">
                <strong>{error.url}</strong>: {error.error}
              </div>
            ))}
          </div>
        </div>
      )}
    </motion.div>
  );
};

export default BatchResultsTable;
