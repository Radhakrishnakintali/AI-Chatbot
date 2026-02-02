import React, { useState } from 'react';
import Dashboard from './components/Dashboard';
import ChatInterface from './components/ChatInterface';

function App() {
  const [isChatOpen, setIsChatOpen] = useState(false);

  const openChat = () => setIsChatOpen(true);
  const closeChat = () => setIsChatOpen(false);

  return (
    <div className="App">
      <Dashboard onOpenChat={openChat} />
      {isChatOpen && <ChatInterface onClose={closeChat} />}
    </div>
  );
}

export default App;