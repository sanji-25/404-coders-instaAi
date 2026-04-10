import { motion } from 'framer-motion';
import { PieChart as RePieChart, Pie, Cell, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { PieChart, TrendingUp } from 'lucide-react';

const fadeInUp = {
  initial: { opacity: 0, y: 30 },
  animate: { opacity: 1, y: 0 },
  transition: { duration: 0.6, ease: 'easeOut' }
};

const AnalyticsCharts = ({ analytics, theme }) => {
  if (!analytics) return null;

  const chartTextColor = theme === 'dark' ? '#9CA3AF' : '#4B5563';
  const chartGridColor = theme === 'dark' ? '#2A2D35' : '#E5E7EB';

  const categoryData = [
    { name: 'B2B', value: analytics.category_distribution.B2B, color: '#002FA7' },
    { name: 'B2C', value: analytics.category_distribution.B2C, color: '#FFD600' }
  ];

  const interestData = [
    { name: 'High', value: analytics.interest_levels.High, color: '#00A651' },
    { name: 'Medium', value: analytics.interest_levels.Medium, color: '#FFD600' },
    { name: 'Low', value: analytics.interest_levels.Low, color: '#4B5563' }
  ];

  return (
    <div className="grid md:grid-cols-2 gap-8">
      {/* Category Distribution */}
      <motion.div variants={fadeInUp} initial="initial" animate="animate" className="border border-border p-8 bg-card flex flex-col items-center">
        <div className="flex items-center space-x-2 mb-8 self-start">
          <PieChart className="w-5 h-5 text-[#002FA7]" strokeWidth={1.5} />
          <h3 className="text-xl font-bold text-foreground" style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }}>Market Classification</h3>
        </div>
        <div className="w-full h-64">
          <ResponsiveContainer width="100%" height="100%">
            <RePieChart>
              <Pie
                data={categoryData}
                cx="50%"
                cy="50%"
                innerRadius={60}
                outerRadius={80}
                paddingAngle={5}
                dataKey="value"
              >
                {categoryData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={entry.color} />
                ))}
              </Pie>
              <Tooltip 
                contentStyle={{ backgroundColor: 'hsl(var(--card))', borderColor: 'hsl(var(--border))', color: 'hsl(var(--foreground))' }}
                itemStyle={{ color: 'hsl(var(--foreground))' }}
              />
            </RePieChart>
          </ResponsiveContainer>
        </div>
        <div className="flex justify-center space-x-8 mt-4">
          {categoryData.map((entry) => (
            <div key={entry.name} className="flex items-center space-x-2">
              <div className="w-3 h-3 rounded-full" style={{ backgroundColor: entry.color }} />
              <span className="text-xs font-bold text-muted-foreground uppercase tracking-widest">{entry.name}</span>
            </div>
          ))}
        </div>
      </motion.div>

      {/* Interest Levels */}
      <motion.div variants={fadeInUp} initial="initial" animate="animate" transition={{ delay: 0.2 }} className="border border-border p-8 bg-card">
        <div className="flex items-center space-x-2 mb-8">
          <TrendingUp className="w-5 h-5 text-[#00A651]" strokeWidth={1.5} />
          <h3 className="text-xl font-bold text-foreground" style={{ fontFamily: 'Cabinet Grotesk, sans-serif' }}>Commercial Intent Analytics</h3>
        </div>
        <div className="w-full h-64">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={interestData}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke={chartGridColor} />
              <XAxis 
                dataKey="name" 
                axisLine={false} 
                tickLine={false} 
                tick={{ fill: chartTextColor, fontSize: 12, fontWeight: 500 }}
              />
              <YAxis 
                axisLine={false} 
                tickLine={false} 
                tick={{ fill: chartTextColor, fontSize: 12, fontWeight: 500 }}
              />
              <Tooltip 
                cursor={{ fill: 'transparent' }}
                contentStyle={{ backgroundColor: 'hsl(var(--card))', borderColor: 'hsl(var(--border))' }}
              />
              <Bar dataKey="value" radius={[4, 4, 0, 0]}>
                {interestData.map((entry, index) => (
                  <Cell key={`cell-bar-${index}`} fill={entry.color} />
                ))}
              </Bar>
            </BarChart>
          </ResponsiveContainer>
        </div>
      </motion.div>
    </div>
  );
};

export default AnalyticsCharts;
