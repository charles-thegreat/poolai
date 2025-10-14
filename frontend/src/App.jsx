import React, { useState, useRef, useEffect } from 'react';
import './App.css';
import api from './api';

function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);
  // console.log(import.meta.env.VITE_OPENAI_API_KEY);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

//   // Optional: only if your Django API uses CSRF with session auth (same-origin)
// function getCookie(name) {
//   const value = `; ${document.cookie}`;
//   const parts = value.split(`; ${name}=`);
//   if (parts.length === 2) return parts.pop().split(';').shift();
//   return null;
// }

const sendMessage = async () => {
  if (!input.trim()) return;

  // Show the user's message immediately
  const userMessage = { role: 'user', content: input };
  const updatedMessages = [...messages, userMessage];
  setMessages(updatedMessages);
  setInput('');
  setIsLoading(true);

  try {
    const res = await api.fetch('/api/chat/', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        // Include CSRF header only if your Django setup requires it:
        // ...(getCookie('csrftoken') ? { 'X-CSRFToken': getCookie('csrftoken') } : {})
      },
      body: JSON.stringify({ message: userMessage.content })
    });

    // Non-2xx -> throw with status info
    if (!res.ok) {
      const maybeJson = await res.json().catch(() => null);
      const serverMsg = maybeJson?.error || `HTTP ${res.status}`;
      throw new Error(serverMsg);
    }

    const data = await res.json();
    const assistantMessage = {
      role: 'assistant',
      content: data.reply ?? '(No reply received)'
    };
    setMessages(prev => [...prev, assistantMessage]);

  } catch (err) {
    console.error('Chat error:', err);
    const errorMessage = {
      role: 'assistant',
      content: `Error: ${err.message}.`
    };
    setMessages(prev => [...prev, errorMessage]);
  } finally {
    setIsLoading(false);
  }
};

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const clearChat = () => {
    setMessages([]);
  };

  return (
    <div className="app">
      <div className="header">
        <h1 className="title">Pool AI</h1>
        <button 
          onClick={clearChat} 
          className="clear-btn"
        >
          Clear
        </button>
      </div>
      
      <div className="messages">
        {messages.length === 0 && (
          <div className="empty-state">
            <p>Start a conversation with Pool AI!</p>
            <p className="empty-subtitle">
              Pool AI can help when a manager isn't available or if you just want a second opinion.
            </p>
          </div>
        )}
        {messages.map((message, index) => (
          <div 
            key={index} 
            className={`message-container ${message.role}`}
          >
            <div 
              className={`message ${message.role === 'user' ? 'user-message' : 'assistant-message'}`}
            >
              {message.content}
            </div>
          </div>
        ))}
        {isLoading && (
          <div className="message assistant-message">
            <div className="typing">
              Thinking
              <span className="typing-dots">
                <span>.</span>
                <span>.</span>
                <span>.</span>
              </span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>
      
      <div className="input-area">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Type a message..."
          disabled={isLoading}
          className="message-input"
        />
        <button 
          onClick={sendMessage} 
          disabled={isLoading || !input.trim()}
          className="send-btn"
        >
          Send
        </button>
      </div>
    </div>
  );
}

export default App;