import React, { useState, useRef, useEffect } from 'react';
import ChatMessages from './ChatMessages';
import ChatInput from './ChatInput';

const ChatInterface = ({ onClose }) => {
  const [messages, setMessages] = useState([
    {
      id: 1,
      type: 'assistant',
      content: `<strong>Welcome to LUMINA AI Assistant v2.3!</strong><br><br>
        I can help you analyze pharmaceutical deviation data. Here are some examples:
        <br><br>
        • <span class="example-query">"What information can I get about deviations"</span><br>
        • <span class="example-query">"What can you tell me about CAPA data"</span><br>
        • <span class="example-query">"List high-risk deviations from last 3 months"</span><br>
        • <span class="example-query">"List CAPAs from last month"</span><br>
        • <span class="example-query">"Show deviation trends over time"</span><br>
        • <span class="example-query">"Distribution of deviations by site"</span><br>
        • <span class="example-query">"Provide insights about recent deviations"</span><br>
        • <span class="example-query">"Analyze CAPA effectiveness patterns"</span><br><br>
        
        What would you like to analyze?`
    }
  ]);
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const sendMessage = async (message) => {
    if (!message.trim()) return;

    // Add user message
    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: message
    };
    setMessages(prev => [...prev, userMessage]);

    // Add processing message
    const processingMessage = {
      id: Date.now() + 1,
      type: 'processing',
      content: 'AI is analyzing your query...'
    };
    setMessages(prev => [...prev, processingMessage]);
    setIsLoading(true);

    try {
      const response = await fetch('/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ message })
      });

      const data = await response.json();

      // Remove processing message
      setMessages(prev => prev.filter(msg => msg.id !== processingMessage.id));

      // Add AI response
      const aiMessage = {
        id: Date.now() + 2,
        type: 'assistant',
        content: data.response
      };
      setMessages(prev => [...prev, aiMessage]);

      // Add suggestions if available
      if (data.suggestions && data.suggestions.length > 0) {
        const suggestionsMessage = {
          id: Date.now() + 3,
          type: 'suggestions',
          content: data.suggestions
        };
        setMessages(prev => [...prev, suggestionsMessage]);
      }

      // Handle charts and tables - add them as special message types
      if (data.show_in_right_panel && (data.data || data.chart_config)) {
        const visualMessage = {
          id: Date.now() + 4,
          type: 'visualization',
          data: data
        };
        setMessages(prev => [...prev, visualMessage]);
      }

    } catch (error) {
      console.error('Error:', error);
      // Remove processing message
      setMessages(prev => prev.filter(msg => msg.id !== processingMessage.id));
      
      const errorMessage = {
        id: Date.now() + 2,
        type: 'assistant',
        content: 'Sorry, I encountered an error processing your request. Please try again.'
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const sendExampleQuery = (query) => {
    sendMessage(query);
  };

  return (
    <div className="fixed inset-0 z-50 flex justify-end animate-slide-in">
      <div className="bg-white shadow-2xl border-l border-gray-200 flex flex-col overflow-hidden w-3/4 max-w-4xl h-full">
        
        {/* Header */}
        <div className="bg-blue-600 text-white px-5 py-4 flex justify-between items-center border-b border-blue-700">
          <div className="text-lg font-semibold">🤖 AI Assistant</div>
          <button
            onClick={onClose}
            className="p-2 hover:bg-blue-700 rounded transition-colors text-xl"
            title="Close chat"
          >
            ×
          </button>
        </div>

        {/* Single Panel - Chat with integrated charts/tables */}
        <div className="flex flex-col flex-1 overflow-hidden">
          <ChatMessages 
            messages={messages} 
            onExampleQuery={sendExampleQuery}
            messagesEndRef={messagesEndRef}
          />
          
          <ChatInput 
            onSendMessage={sendMessage}
            isLoading={isLoading}
          />
        </div>
      </div>
    </div>
  );
};

export default ChatInterface;