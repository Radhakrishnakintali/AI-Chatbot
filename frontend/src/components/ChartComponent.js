import React from 'react';
import {
  BarChart,
  Bar,
  LineChart,
  Line,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer
} from 'recharts';

const ChartComponent = ({ config }) => {
  if (!config || !config.chart_data || config.chart_data.length === 0) {
    return (
      <div className="h-80 flex items-center justify-center text-gray-500">
        No chart data available
      </div>
    );
  }

  const { chart_type = 'bar', chart_data, title } = config;
  
  // Transform data for Recharts format
  const chartData = chart_data.map(item => ({
    name: item.label || item.x || item.name || '',
    value: item.value || item.y || item.count || 0,
    ...item // Include any additional properties
  }));

  // Color palette for charts
  const colors = [
    '#3b82f6', '#ef4444', '#10b981', '#f59e0b', 
    '#8b5cf6', '#06b6d4', '#84cc16', '#f97316'
  ];

  // Custom tooltip formatter to show exact values
  const customTooltipFormatter = (value, name) => {
    // Check if the value is a whole number (integer)
    if (Number.isInteger(value)) {
      return [value, name];
    }
    // For decimal values, remove trailing zeros
    const formattedValue = parseFloat(value.toFixed(10)); // Handle floating point precision
    return [formattedValue, name];
  };

  // Custom tooltip for pie chart
  const customPieTooltip = ({ active, payload }) => {
    if (active && payload && payload.length) {
      const data = payload[0];
      const value = data.value;
      const name = data.name;
      
      // Format value same way as other charts
      const formattedValue = Number.isInteger(value) ? value : parseFloat(value.toFixed(10));
      
      return (
        <div className="bg-white p-2 border border-gray-300 rounded shadow">
          <p className="text-gray-800">{`${name}: ${formattedValue}`}</p>
        </div>
      );
    }
    return null;
  };

  const renderChart = () => {
    switch (chart_type) {
      case 'line':
        return (
          <ResponsiveContainer width="100%" height={300}>
            <LineChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis 
                dataKey="name" 
                tick={{ fontSize: 12 }}
                angle={-45}
                textAnchor="end"
                height={60}
                label={{ 
                  value: config.x_axis_label || config.xAxisLabel || 'X Axis', 
                  position: 'insideBottom', 
                  offset: -5,
                  style: { textAnchor: 'middle', fontSize: '14px', fontWeight: 'bold' }
                }}
              />
              <YAxis 
                tick={{ fontSize: 12 }}
                label={{ 
                  value: config.y_axis_label || config.yAxisLabel || 'Y Axis', 
                  angle: -90, 
                  position: 'insideLeft',
                  style: { textAnchor: 'middle', fontSize: '14px', fontWeight: 'bold' }
                }}
              />
              <Tooltip formatter={customTooltipFormatter} />
              <Legend />
              <Line 
                type="monotone" 
                dataKey="value" 
                stroke="#3b82f6" 
                strokeWidth={2}
                dot={{ fill: '#3b82f6', strokeWidth: 2, r: 4 }}
                name={title || 'Value'}
              />
            </LineChart>
          </ResponsiveContainer>
        );

      case 'pie':
        return (
          <ResponsiveContainer width="100%" height={300}>
            <PieChart>
              <Pie
                data={chartData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                outerRadius={80}
                fill="#8884d8"
                dataKey="value"
              >
                {chartData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={colors[index % colors.length]} />
                ))}
              </Pie>
              <Tooltip content={customPieTooltip} />
              <Legend />
            </PieChart>
          </ResponsiveContainer>
        );

      case 'bar':
      default:
        return (
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis 
                dataKey="name" 
                tick={{ fontSize: 12 }}
                angle={-45}
                textAnchor="end"
                height={60}
                label={{ 
                  value: config.x_axis_label || config.xAxisLabel || 'X Axis', 
                  position: 'insideBottom', 
                  offset: -5,
                  style: { textAnchor: 'middle', fontSize: '14px', fontWeight: 'bold' }
                }}
              />
              <YAxis 
                tick={{ fontSize: 12 }}
                label={{ 
                  value: config.y_axis_label || config.yAxisLabel || 'Y Axis', 
                  angle: -90, 
                  position: 'insideLeft',
                  style: { textAnchor: 'middle', fontSize: '14px', fontWeight: 'bold' }
                }}
              />
              <Tooltip formatter={customTooltipFormatter} />
              <Legend />
              <Bar 
                dataKey="value" 
                fill="#3b82f6"
                name={title || 'Value'}
              />
            </BarChart>
          </ResponsiveContainer>
        );
    }
  };

  return (
    <div className="w-full">
      {renderChart()}
    </div>
  );
};

export default ChartComponent;