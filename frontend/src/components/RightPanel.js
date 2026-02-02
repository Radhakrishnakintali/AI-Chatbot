import React from 'react';
import DataTable from './DataTable';
import ChartComponent from './ChartComponent';

const RightPanel = ({ data, className }) => {
  if (!data) {
    return (
      <div className={`bg-gray-50 flex flex-col ${className}`}>
        <div className="flex-1 flex items-center justify-center">
          <p className="text-gray-500 text-center">
            Charts and tables will appear here when you ask data questions.
          </p>
        </div>
      </div>
    );
  }

  const { chart_config, data: tableData, query_type, show_in_right_panel } = data;

  if (!show_in_right_panel) {
    return (
      <div className={`bg-gray-50 flex flex-col ${className}`}>
        <div className="flex-1 flex items-center justify-center">
          <p className="text-gray-500 text-center">
            Charts and tables will appear here when you ask data questions.
          </p>
        </div>
      </div>
    );
  }

  const isVisualizationQuery = query_type === 'visualization' || 
                               query_type === 'trends' || 
                               query_type === 'analysis';
  const isInsightsQuery = query_type === 'insights';

  // Determine what to show
  const shouldShowChart = chart_config && !isInsightsQuery;
  const shouldShowTable = isInsightsQuery ||
                         !chart_config || 
                         (data.user_query && (
                           data.user_query.toLowerCase().includes('data') ||
                           data.user_query.toLowerCase().includes('table') ||
                           data.user_query.toLowerCase().includes('dane') ||
                           data.user_query.toLowerCase().includes('tabela')
                         ));

  return (
    <div className={`bg-white flex flex-col overflow-hidden ${className}`}>
      <div className="flex-1 p-5 overflow-x-auto overflow-y-auto scrollbar-wide">
        
        {/* Chart Section */}
        {shouldShowChart && (
          <div className="mb-6">
            <h4 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
              📈 {chart_config.title || 'Chart'}
            </h4>
            <div className="bg-white border border-gray-200 rounded-lg p-4">
              <ChartComponent config={chart_config} />
            </div>
          </div>
        )}

        {/* Table Section */}
        {shouldShowTable && tableData && tableData.length > 0 && (
          <div>
            <h4 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
              📋 Data Results ({tableData.length} records)
            </h4>
            <DataTable data={tableData} />
          </div>
        )}

        {/* No Data Message */}
        {!shouldShowChart && (!shouldShowTable || !tableData || tableData.length === 0) && (
          <div className="flex-1 flex items-center justify-center">
            <p className="text-gray-500 text-center">
              No data or charts to display for this query.
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

export default RightPanel;