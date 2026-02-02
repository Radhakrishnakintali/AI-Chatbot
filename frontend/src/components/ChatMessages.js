import React, { useState } from 'react';
import DataTable from './DataTable';
import ChartComponent from './ChartComponent';

const ChatMessages = ({ messages, onExampleQuery, messagesEndRef }) => {
  const [copiedMessageId, setCopiedMessageId] = useState(null);
  
  const formatMessage = (content) => {
    if (!content) return '';
    
    // Handle HTML content directly for structured responses
    if (content.includes('<div class="section-header">')) {
      return { __html: content };
    }
    
    // Format text to HTML for regular messages
    const lines = content.split('||');
    let formattedLines = [];
    
    for (let i = 0; i < lines.length; i++) {
      const line = lines[i].trim();
      
      if (line === '') {
        formattedLines.push('<br>');
        continue;
      }
      
      // Check if line starts with emoji and has **bold** (section header)
      const headerMatch = line.match(/^([🔍📊⚠️🏭📋👥📅📈🔗💡🎯🚀]+)\s+\*\*(.*?)\*\*(.*)$/);
      if (headerMatch) {
        const formatted = `<div class="section-header">${headerMatch[1]} ${headerMatch[2]}</div>`;
        formattedLines.push(formatted);
        continue;
      }
      
      // Check if line starts with bullet point
      const bulletMatch = line.match(/^- (.+)$/);
      if (bulletMatch) {
        const formatted = `<div class="bullet-point">• ${bulletMatch[1]}</div>`;
        formattedLines.push(formatted);
        continue;
      }
      
      // Regular line - convert **bold** to <strong>
      let formattedLine = line.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
      formattedLines.push(formattedLine);
    }
    
    const result = formattedLines.join('<br>')
      .replace(/(<br>){3,}/g, '<br><br>')
      .replace(/^<br>/, '')
      .replace(/<br>$/, '');
    
    return { __html: result };
  };

  const handleExampleClick = (e) => {
    const query = e.target.textContent.replace(/"/g, '');
    onExampleQuery(query);
  };

  // Function to get plain text from HTML content
  const getPlainTextFromHTML = (htmlContent) => {
    const tempDiv = document.createElement('div');
    tempDiv.innerHTML = htmlContent;
    return tempDiv.textContent || tempDiv.innerText || '';
  };

  // Function to copy message content
  const copyMessage = async (message) => {
    let textToCopy = '';
    
    if (message.type === 'user' || message.type === 'processing' || message.type === 'system') {
      textToCopy = message.content;
    } else if (message.type === 'assistant') {
      // Convert HTML formatted content back to plain text
      const formatted = formatMessage(message.content);
      if (formatted.__html) {
        textToCopy = getPlainTextFromHTML(formatted.__html);
      } else {
        textToCopy = message.content;
      }
    } else if (message.type === 'suggestions') {
      textToCopy = 'Suggestions:\n' + message.content.join('\n');
    } else if (message.type === 'visualization') {
      // For visualization, copy the data or chart info
      if (message.data.chart_config) {
        textToCopy = `Chart: ${message.data.chart_config.title || 'Chart'}\n`;
        if (message.data.data && message.data.data.length > 0) {
          textToCopy += 'Data:\n' + JSON.stringify(message.data.data, null, 2);
        }
      } else if (message.data.data && message.data.data.length > 0) {
        textToCopy = `Data Results (${message.data.data.length} records):\n` + 
                     JSON.stringify(message.data.data, null, 2);
      }
    }

    try {
      await navigator.clipboard.writeText(textToCopy);
      setCopiedMessageId(message.id);
      setTimeout(() => setCopiedMessageId(null), 2000); // Reset after 2 seconds
    } catch (err) {
      console.error('Failed to copy text: ', err);
      // Fallback for older browsers
      const textArea = document.createElement('textarea');
      textArea.value = textToCopy;
      document.body.appendChild(textArea);
      textArea.select();
      document.execCommand('copy');
      document.body.removeChild(textArea);
      setCopiedMessageId(message.id);
      setTimeout(() => setCopiedMessageId(null), 2000);
    }
  };

  return (
    <div className="flex-1 p-5 overflow-y-auto bg-gray-50 scrollbar-thin">
      {messages.map((message) => (
        <div key={message.id} className="mb-4">
          {message.type === 'user' && (
            <div className="flex justify-end">
              <div className="bg-blue-600 text-white px-4 py-3 rounded-xl max-w-4/5 break-words relative group">
                {message.content}
                <button
                  onClick={() => copyMessage(message)}
                  className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity duration-200 p-1 hover:bg-blue-700 rounded text-xs"
                  title="Copy message"
                >
                  {copiedMessageId === message.id ? '✓' : '📋'}
                </button>
              </div>
            </div>
          )}
          
          {message.type === 'assistant' && (
            <div className="flex justify-start">
              <div className="bg-white border border-gray-200 px-4 py-3 rounded-xl max-w-4/5 break-words relative group">
                <div 
                  dangerouslySetInnerHTML={formatMessage(message.content)}
                  onClick={handleExampleClick}
                  className="[&_.example-query]:text-blue-600 [&_.example-query]:cursor-pointer [&_.example-query]:px-1 [&_.example-query]:py-0.5 [&_.example-query]:rounded [&_.example-query]:transition-all [&_.example-query]:duration-200 hover:[&_.example-query]:bg-blue-50 hover:[&_.example-query]:underline hover:[&_.example-query]:translate-x-0.5 hover:[&_.example-query]:shadow-sm [&_.section-header]:mt-4 [&_.section-header]:mb-2 [&_.section-header]:font-bold [&_.section-header]:text-gray-900 [&_.section-header]:text-base [&_.section-header]:border-b [&_.section-header]:border-gray-200 [&_.section-header]:pb-1 [&_.section-header]:block [&_.bullet-point]:ml-5 [&_.bullet-point]:mb-1.5 [&_.bullet-point]:text-gray-700 [&_.bullet-point]:block"
                />
                <button
                  onClick={() => copyMessage(message)}
                  className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity duration-200 p-1 hover:bg-gray-100 rounded text-xs text-gray-600"
                  title="Copy message"
                >
                  {copiedMessageId === message.id ? '✓' : '📋'}
                </button>
              </div>
            </div>
          )}
          
          {message.type === 'processing' && (
            <div className="flex justify-start">
              <div className="bg-gray-100 text-gray-600 px-4 py-3 rounded-xl italic relative group">
                {message.content}
                <button
                  onClick={() => copyMessage(message)}
                  className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity duration-200 p-1 hover:bg-gray-200 rounded text-xs text-gray-600"
                  title="Copy message"
                >
                  {copiedMessageId === message.id ? '✓' : '📋'}
                </button>
              </div>
            </div>
          )}
          
          {message.type === 'system' && (
            <div className="flex justify-center">
              <div className="bg-blue-50 text-blue-800 border border-blue-200 px-4 py-2 rounded-xl text-sm text-center relative group">
                {message.content}
                <button
                  onClick={() => copyMessage(message)}
                  className="absolute top-1 right-1 opacity-0 group-hover:opacity-100 transition-opacity duration-200 p-1 hover:bg-blue-100 rounded text-xs text-blue-600"
                  title="Copy message"
                >
                  {copiedMessageId === message.id ? '✓' : '📋'}
                </button>
              </div>
            </div>
          )}
          
          {message.type === 'suggestions' && (
            <div className="mt-4 relative group">
              <div className="text-sm font-semibold text-gray-700 mb-2">💡 You might also ask:</div>
              <div className="flex flex-wrap gap-2">
                {message.content.map((suggestion, index) => (
                  <button
                    key={index}
                    onClick={() => onExampleQuery(suggestion)}
                    className="bg-gray-200 hover:bg-gray-300 text-gray-700 px-3 py-1.5 rounded-full text-xs transition-colors"
                  >
                    {suggestion}
                  </button>
                ))}
              </div>
              <button
                onClick={() => copyMessage(message)}
                className="absolute top-0 right-0 opacity-0 group-hover:opacity-100 transition-opacity duration-200 p-1 hover:bg-gray-100 rounded text-xs text-gray-600"
                title="Copy suggestions"
              >
                {copiedMessageId === message.id ? '✓' : '📋'}
              </button>
            </div>
          )}

          {message.type === 'visualization' && (
            <div className="flex justify-start">
              <div className="bg-white border border-gray-200 rounded-xl max-w-full w-full overflow-hidden relative group">
                <div className="p-4">
                  {/* Priority 1: Chart Section - Show if chart data exists */}
                  {message.data.chart_config ? (
                    <div>
                      <h4 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
                        📈 {message.data.chart_config.title || 'Chart'}
                      </h4>
                      <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
                        <ChartComponent config={message.data.chart_config} />
                      </div>
                    </div>
                  ) : (
                    /* Priority 2: Table Section - Show only if no chart data exists but table data exists */
                    message.data.data && message.data.data.length > 0 && (
                      <div>
                        <h4 className="text-lg font-semibold text-gray-800 mb-4 flex items-center">
                          📋 Data Results ({message.data.data.length} records)
                        </h4>
                        <div className="overflow-x-auto">
                          <DataTable data={message.data.data} />
                        </div>
                      </div>
                    )
                  )}
                </div>
                <button
                  onClick={() => copyMessage(message)}
                  className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 transition-opacity duration-200 p-1 hover:bg-gray-100 rounded text-xs text-gray-600"
                  title="Copy data"
                >
                  {copiedMessageId === message.id ? '✓' : '📋'}
                </button>
              </div>
            </div>
          )}
        </div>
      ))}
      <div ref={messagesEndRef} />
    </div>
  );
};

export default ChatMessages;