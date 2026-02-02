import React from 'react';

const Dashboard = ({ onOpenChat }) => {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center">
      <div className="text-center bg-white p-16 rounded-3xl shadow-2xl max-w-2xl w-11/12 animate-fade-in">
        <div className="text-5xl font-bold text-blue-600 mb-4">
          LUMINA
        </div>
        <div className="text-xl text-gray-500 mb-8">
          Pharmaceutical Deviation Management System
        </div>
        <div className="text-gray-600 leading-relaxed mb-12 text-lg">
          Intelligent AI-powered analysis of pharmaceutical deviations, CAPA effectiveness, 
          and manufacturing performance. Ask questions in natural language and get instant 
          insights from your quality data.
        </div>
        <button
          onClick={onOpenChat}
          className="bg-gradient-to-r from-blue-600 to-blue-700 text-white px-8 py-4 rounded-xl text-lg font-semibold 
                   hover:from-blue-700 hover:to-blue-800 transform hover:-translate-y-1 transition-all duration-300 
                   shadow-lg hover:shadow-xl"
        >
          🤖 Start AI Assistant
        </button>
      </div>
    </div>
  );
};

export default Dashboard;