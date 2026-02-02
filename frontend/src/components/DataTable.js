import React from 'react';

const DataTable = ({ data }) => {
  if (!data || data.length === 0) {
    return (
      <div className="text-center py-8 text-gray-500">
        No data available
      </div>
    );
  }

  const columns = Object.keys(data[0]);

  const roundNumber = (value) => {
    if (typeof value === 'number') {
      return Math.round(value * 100) / 100;
    }
    if (typeof value === 'string') {
      // Skip date strings (contain dashes)
      if (value.includes('-') || value.includes('/')) {
        return value;
      }
      const num = parseFloat(value);
      if (!isNaN(num)) {
        return Math.round(num * 100) / 100;
      }
    }
    return value;
  };

  const isDescriptiveColumn = (key, value) => {
    // Check column name for description keywords
    const nameKeywords = ['description', 'comment', 'note', 'detail', 'reason', 'summary', 'remark', 'explanation'];
    if (nameKeywords.some(keyword => key.toLowerCase().includes(keyword))) {
      return true;
    }
    
    // Check if value is long text
    return typeof value === 'string' && value.length > 100;
  };

  const truncateText = (text, maxLength = 100) => {
    if (typeof text === 'string' && text.length > maxLength) {
      return text.substring(0, maxLength) + '...';
    }
    return text;
  };

  // Calculate minimum width to ensure horizontal scrolling
  const minWidthPerColumn = 120;
  const forceMinWidth = Math.max(columns.length * minWidthPerColumn, 1500);

  return (
    <div className="border border-gray-200 rounded-lg overflow-hidden">
      <div className="overflow-x-auto overflow-y-auto max-h-96">
        <table 
          className="w-full border-collapse text-sm"
          style={{ minWidth: `${forceMinWidth}px`, width: `${forceMinWidth}px` }}
        >
          <thead className="bg-gray-50 sticky top-0 z-10">
            <tr>
              {columns.map((column) => (
                <th
                  key={column}
                  className="px-3 py-2 text-left font-semibold text-gray-700 border-b border-gray-200 text-xs whitespace-pre-line text-center"
                >
                  {column.replace(/_/g, ' ')}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {data.map((row, index) => (
              <tr key={index} className="hover:bg-gray-50">
                {columns.map((column) => {
                  const value = row[column];
                  const roundedValue = roundNumber(value);
                  const isDescriptive = isDescriptiveColumn(column, value);
                  const displayValue = isDescriptive ? truncateText(roundedValue, 120) : roundedValue;
                  
                  return (
                    <td
                      key={column}
                      className={`px-3 py-2 border-b border-gray-200 text-xs ${
                        isDescriptive 
                          ? 'max-w-xs break-words whitespace-normal' 
                          : 'whitespace-nowrap'
                      }`}
                      title={isDescriptive && typeof roundedValue === 'string' && roundedValue.length > 120 ? roundedValue : undefined}
                    >
                      {displayValue !== null && displayValue !== undefined ? String(displayValue) : ''}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default DataTable;