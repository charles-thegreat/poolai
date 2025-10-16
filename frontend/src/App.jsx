import React, { useState, useRef, useEffect } from 'react';
import './App.css';
import api from './api';

function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const sendMessage = async () => {
    if (!input.trim()) return;

    // optimistic user message
    const userMessage = { role: 'user', content: input };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    try {
      const res = await api.post('/chat/', { message: userMessage.content });
      // Axios throws on non-2xx, so if we’re here it succeeded
      const { reply, sources } = res.data || {};

      setMessages(prev => [
        ...prev,
        {
          role: 'assistant',
          content: reply ?? '(No reply received)',
          sources: Array.isArray(sources) ? sources : []
        }
      ]);
    } catch (err) {
      const msg =
        err?.response?.data?.error ||
        err?.message ||
        'Unknown error';
      setMessages(prev => [
        ...prev,
        { role: 'assistant', content: `Error: ${msg}` }
      ]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const clearChat = () => setMessages([]);

  return (
    <div className="app">
      <div className="header">
        <h1 className="title">Pool AI</h1>
        <button onClick={clearChat} className="clear-btn">Clear</button>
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
          <div key={index} className={`message-container ${message.role}`}>
            <div className={`message ${message.role === 'user' ? 'user-message' : 'assistant-message'}`}>
              <div>{message.content}</div>

              {/* Render sources (from backend) */}
              {message.role === 'assistant' && Array.isArray(message.sources) && message.sources.length > 0 && (
                <div className="sources">
                  <div className="sources-title">Sources</div>
                  <ul className="sources-list">
                    {message.sources.map((s, i) => (
                      <li key={`${s.file_id || 'file'}-${s.index ?? i}`}>
                        <span className="source-filename">{s.filename || s.file_id || 'unknown'}</span>
                        {typeof s.index === 'number' ? <span className="source-index"> (ref #{s.index})</span> : null}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </div>
        ))}

        {isLoading && (
          <div className="message assistant-message">
            <div className="typing">
              Thinking<span className="typing-dots"><span>.</span><span>.</span><span>.</span></span>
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
          onKeyDown={handleKeyDown}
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
