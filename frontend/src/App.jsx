import React, { useState, useRef, useEffect } from 'react';
import './App.css';
import './QuickActions.css';
import './variables.css';
import './Sidebar.css';
import api from './api';
import QuickActions from './QuickActions';
import Sidebar from './Sidebar';
import DOMPurify from 'dompurify'; // npm i dompurify

function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [responseId, setResponseId] = useState(null);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    console.log('responseId updated:', responseId);
    scrollToBottom();
  }, [messages]);

  const sendMessage = async () => {
    if (!input.trim()) return;

    const userMessage = { role: 'user', kind: 'text', content: input };
    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    try {
      console.log('Sending message with response ID:', responseId);
      const res = await api.post('/chat/', { message: userMessage.content,
        previous_response_id: responseId
       });
      const { reply, sources, response_id } = res.data || {};
      console.log('API response:', res.data);
      setResponseId(response_id);
      console.log('Received response ID:', response_id);
      console.log('stored resposne id',responseId);

      const raw = String(reply ?? '');
      const looksLikeHtml = /<\/?[a-z][\s\S]*>/i.test(raw);

      if (looksLikeHtml) {
        const clean = DOMPurify.sanitize(raw);
        setMessages(prev => [
          ...prev,
          {
            role: 'assistant',
            kind: 'html',
            content: clean,
            sources: Array.isArray(sources) ? sources : [],
          },
        ]);
      } else {
        setMessages(prev => [
          ...prev,
          {
            role: 'assistant',
            kind: 'text',
            content: raw || '(No reply received)',
            sources: Array.isArray(sources) ? sources : [],
          },
        ]);
      }
    } catch (err) {
      const msg = err?.response?.data?.error || err?.message || 'Unknown error';
      setMessages(prev => [
        ...prev,
        { role: 'assistant', kind: 'text', content: `Error: ${msg}` },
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

const clearChat = () => {
  setMessages([]);
  setResponseId(null);
};


  return (
    <div className="app">
      {/* Header */}
      <div className="header">
        <div>
          <picture>
            <source media="(max-width: 768px)" srcSet="/optus_resin_square_logo.png"  width={60} height={60}/>
            <img
              src="/2510_Optus_Logo_Horizontal_Main.png"
              alt="Ops Sherpa Logo"
              className="logo"
              width={250}
              height={60}
            />
          </picture>
        </div>
        <div className="title-container">
          <h1 className="title">Ops Sherpa</h1>
          <p className="subtitle">Carries the knowledge, lightens the load</p>
        </div>
        <button onClick={clearChat} className="clear-btn">
          + New Conversation
        </button>
      </div>

      {/* Sidebar + Chat layout */}
      <div className="content">
        {/* Sidebar on the left */}
        <Sidebar
          onChange={(selectedIds) => {
            console.log('Selected roles:', selectedIds);
          }}
        />

        {/* Chat Pane */}
        <div className="chat-pane">
          <div className="messages">
            {messages.length === 0 && (
              <div className="empty-state">
                <p>Start a conversation with Ops Sherpa!</p>
                <p className="empty-subtitle">
                  Can pull specs, data sheets, or warranty language from Optus
                  docs, and give realtime assistance.
                </p>
              </div>
            )}

            {messages.map((message, index) =>
              message.kind === 'html' ? (
                <div key={index} className={`message-container assistant`}>
                  <div className="message assistant-message">
                    <div dangerouslySetInnerHTML={{ __html: message.content }} />

                    {Array.isArray(message.sources) && message.sources.length > 0 && (
                      <div className="sources">
                        <div className="sources-title"><b>Sources</b></div>
                        <ul className="sources-list">
                          {message.sources.map((s, i) => (
                            <li key={`${s.file_id || 'file'}-${s.index ?? i}`}>
                              <span className="source-filename">
                                {s.filename || s.file_id || 'unknown'}
                              </span>
                              {typeof s.index === 'number' ? (
                                <span className="source-index"> (ref #{s.index})</span>
                              ) : null}
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                </div>
              ) : (
                <div key={index} className={`message-container ${message.role}`}>
                  <div
                    className={`message ${
                      message.role === 'user' ? 'user-message' : 'assistant-message'
                    }`}
                  >
                    <div>{message.content}</div>

                    {message.role === 'assistant' &&
                      Array.isArray(message.sources) &&
                      message.sources.length > 0 && (
                        <div className="sources">
                          <div className="sources-title"><b>Sources</b></div>
                          <ul className="sources-list">
                            {message.sources.map((s, i) => (
                              <li key={`${s.file_id || 'file'}-${s.index ?? i}`}>
                                <span className="source-filename">
                                  {s.filename || s.file_id || 'unknown'}
                                </span>
                                {typeof s.index === 'number' ? (
                                  <span className="source-index"> (ref #{s.index})</span>
                                ) : null}
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}
                  </div>
                </div>
              )
            )}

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

          {/* Optional Quick Actions */}
          <QuickActions
            onPick={(text, action, opts) => {
              setInput(text);
              if (opts?.send) setTimeout(() => sendMessage(), 0);
            }}
          />

          {/* Input area */}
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
      </div>
    </div>
  );
}

export default App;