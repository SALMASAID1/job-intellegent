import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { useTheme } from '../contexts/ThemeContext';

const VELOCITY_DATA = [
  { month: 'Oct', demand: 45, supply: 30 },
  { month: 'Nov', demand: 52, supply: 35 },
  { month: 'Dec', demand: 48, supply: 42 },
  { month: 'Jan', demand: 61, supply: 38 },
  { month: 'Feb', demand: 55, supply: 45 },
  { month: 'Mar', demand: 72, supply: 40 },
  { month: 'Apr', demand: 85, supply: 35 },
];

export const DemandChart = () => {
  const { theme } = useTheme();
  const isDark = theme === 'dark';

  return (
    <div className="h-[200px] w-full pt-4">
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart
          data={VELOCITY_DATA}
          margin={{ top: 10, right: 10, left: -20, bottom: 0 }}
        >
          <defs>
            <linearGradient id="colorDemand" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3}/>
              <stop offset="95%" stopColor="#3b82f6" stopOpacity={0}/>
            </linearGradient>
            <linearGradient id="colorSupply" x1="0" y1="0" x2="0" y2="1">
              <stop offset="5%" stopColor="#8b5cf6" stopOpacity={0.1}/>
              <stop offset="95%" stopColor="#8b5cf6" stopOpacity={0}/>
            </linearGradient>
          </defs>
          <CartesianGrid 
            strokeDasharray="3 3" 
            vertical={false} 
            stroke={isDark ? '#1e293b' : '#f3f4f6'} 
          />
          <XAxis 
            dataKey="month" 
            axisLine={false} 
            tickLine={false} 
            tick={{ fill: holdsTickColor(isDark), fontSize: 9, fontWeight: 700 }}
          />
          <YAxis hide />
          <Tooltip 
            cursor={{ stroke: '#3b82f6', strokeWidth: 2 }}
            contentStyle={{ 
              backgroundColor: isDark ? '#0f172a' : '#ffffff',
              borderRadius: '12px', 
              border: isDark ? '1px solid #1e293b' : 'none', 
              boxShadow: '0 10px 15px -3px rgba(0, 0, 0, 0.1)',
              fontSize: '10px',
              fontWeight: 800,
              padding: '8px 12px'
            }}
          />
          <Area 
            type="monotone" 
            dataKey="demand" 
            stroke="#3b82f6" 
            strokeWidth={3}
            fillOpacity={1} 
            fill="url(#colorDemand)" 
            animationDuration={2000}
          />
          <Area 
            type="monotone" 
            dataKey="supply" 
            stroke="#8b5cf6" 
            strokeWidth={2}
            strokeDasharray="5 5"
            fillOpacity={1} 
            fill="url(#colorSupply)" 
            animationDuration={2500}
          />
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
};

function holdsTickColor(isDark: boolean) {
  return isDark ? '#64748b' : '#94a3b8';
}
