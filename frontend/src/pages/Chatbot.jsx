import React, { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, Activity, Zap, Sparkles } from 'lucide-react';
import { getChatResponse } from '../services/api';

export default function Chatbot() {
  const [messages, setMessages] = useState([
    { role: 'assistant', content: 'Hello! I am your AI trading assistant. Ask me about market trends, specific stocks, or news sentiment. I am ready for analysis.' }
  ]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const formatMessage = (content) => {
    if (!content) return '';
    // Basic markdown parsing
    return content
      .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>') // Bold
      .replace(/^\* (.*?)$/gm, '• $1') // Bullets
      .replace(/\n/g, '<br />'); // Newlines (though pre-wrap handles this, br is safer with innerHTML)
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!input.trim() || loading) return;

    const userMessage = input.trim();
    setInput('');
    setMessages(prev => [...prev, { role: 'user', content: userMessage }]);
    setLoading(true);

    try {
      // Build history for context (exclude the latest user message which is sent separately)
      const history = messages.slice(-5);
      
      const res = await getChatResponse(userMessage, null, history);
      
      if (res.data && res.data.success) {
        setMessages(prev => [...prev, { role: 'assistant', content: res.data.response }]);
      } else {
        setMessages(prev => [...prev, { role: 'assistant', content: 'SYSTEM_ERROR: I encountered an error analyzing that input.' }]);
      }
    } catch (error) {
      console.error("Chat error:", error);
      setMessages(prev => [...prev, { role: 'assistant', content: 'SIGNAL_LOST: Unable to reach the AI server. Please check your connection.' }]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="chatbot-page animate-fade-in" style={{ height: 'calc(100vh - 120px)', display: 'flex', flexDirection: 'column' }}>
      <div className="content-wrapper" style={{ height: '100%', display: 'flex', flexDirection: 'column' }}>
        <header className="page-header" style={{ marginBottom: '2.5rem' }}>
        <div style={{ display: 'inline-flex', alignItems: 'center', gap: '8px', background: 'rgba(255, 0, 255, 0.1)', padding: '6px 16px', borderRadius: '20px', border: '1px solid rgba(255, 0, 255, 0.2)', width: 'fit-content', marginBottom: '1rem' }}>
          <Sparkles size={14} color="var(--accent-magenta)" className="pulse" />
          <span style={{ fontSize: '0.75rem', fontWeight: 700, letterSpacing: '0.1em', color: 'var(--accent-magenta)', textTransform: 'uppercase' }}>Neural Assistant Online</span>
        </div>
        <h1 style={{ fontSize: '3rem', margin: 0 }}>AI Trading <span style={{ background: 'var(--accent-gradient)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>Assistant.</span></h1>
        <p style={{ fontSize: '1rem', opacity: 0.6 }}>Quantum-powered analysis for real-time market intelligence.</p>
      </header>

      <div className="glass-panel chat-container" style={{ 
        flex: 1, 
        display: 'flex', 
        flexDirection: 'column', 
        overflow: 'hidden', 
        padding: 0,
        background: 'rgba(5, 5, 5, 0.8)',
        border: '1px solid var(--panel-border)',
        boxShadow: '0 0 40px rgba(0, 0, 0, 0.5)'
      }}>
        
        <div className="chat-messages" style={{ 
          flex: 1, 
          overflowY: 'auto', 
          padding: '32px', 
          display: 'flex', 
          flexDirection: 'column', 
          gap: '24px',
          background: 'linear-gradient(to bottom, transparent, rgba(0, 229, 255, 0.02))'
        }}>
          {messages.map((msg, idx) => (
            <div key={idx} className={`message ${msg.role}`} style={{
              display: 'flex', 
              gap: '16px', 
              alignSelf: msg.role === 'user' ? 'flex-end' : 'flex-start',
              maxWidth: '85%',
              animation: 'fadeIn 0.3s ease forwards'
            }}>
              {msg.role === 'assistant' && (
                <div className="avatar" style={{ 
                  width: 40, 
                  height: 40, 
                  borderRadius: '12px', 
                  background: 'rgba(0, 229, 255, 0.1)', 
                  border: '1px solid rgba(0, 229, 255, 0.3)',
                  display: 'flex', 
                  alignItems: 'center', 
                  justifyContent: 'center', 
                  flexShrink: 0,
                  boxShadow: '0 0 10px rgba(0, 229, 255, 0.2)'
                }}>
                  <Bot size={22} color="var(--accent-cyan)" />
                </div>
              )}
              
                <div className="message-content" style={{
                  background: msg.role === 'user' ? 'var(--accent-cyan)' : 'rgba(255,255,255,0.03)',
                  padding: '20px 24px',
                  borderRadius: '16px',
                  borderTopRightRadius: msg.role === 'user' ? 4 : '16px',
                  borderTopLeftRadius: msg.role === 'assistant' ? 4 : '16px',
                  border: msg.role === 'user' ? 'none' : '1px solid var(--panel-border)',
                  color: msg.role === 'user' ? '#000' : 'var(--text-primary)',
                  fontWeight: msg.role === 'user' ? 700 : 400,
                  lineHeight: 1.7,
                  fontSize: '1rem',
                  boxShadow: msg.role === 'user' ? '0 10px 20px rgba(0, 229, 255, 0.2)' : 'none',
                  whiteSpace: 'pre-wrap',
                  wordBreak: 'break-word'
                }}
                dangerouslySetInnerHTML={{ __html: formatMessage(msg.content) }}
                />

              {msg.role === 'user' && (
                <div className="avatar" style={{ 
                  width: 40, 
                  height: 40, 
                  borderRadius: '12px', 
                  background: 'rgba(255, 255, 255, 0.05)', 
                  border: '1px solid rgba(255, 255, 255, 0.1)',
                  display: 'flex', 
                  alignItems: 'center', 
                  justifyContent: 'center', 
                  flexShrink: 0 
                }}>
                  <User size={22} color="var(--text-secondary)" />
                </div>
              )}
            </div>
          ))}
          
          {loading && (
            <div className="message assistant" style={{ display: 'flex', gap: '16px', alignSelf: 'flex-start' }}>
              <div className="avatar" style={{ 
                width: 40, 
                height: 40, 
                borderRadius: '12px', 
                background: 'rgba(0, 229, 255, 0.1)', 
                border: '1px solid rgba(0, 229, 255, 0.3)',
                display: 'flex', 
                alignItems: 'center', 
                justifyContent: 'center',
                boxShadow: '0 0 10px rgba(0, 229, 255, 0.2)'
              }}>
                <Bot size={22} color="var(--accent-cyan)" />
              </div>
              <div className="message-content" style={{ 
                background: 'rgba(255,255,255,0.03)', 
                padding: '16px 20px', 
                borderRadius: '16px', 
                borderTopLeftRadius: 4, 
                border: '1px solid var(--panel-border)',
                display: 'flex', 
                gap: '12px', 
                alignItems: 'center',
                color: 'var(--accent-cyan)',
                fontWeight: 700,
                letterSpacing: '0.05em'
              }}>
                <Activity size={18} className="spin" /> DECRYPTING DATA...
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <form onSubmit={handleSubmit} className="chat-input-area" style={{ 
          padding: '24px 32px', 
          borderTop: '1px solid var(--panel-border)', 
          display: 'flex', 
          gap: '16px',
          background: 'rgba(0,0,0,0.4)',
          backdropFilter: 'blur(10px)'
        }}>
          <input 
            type="text" 
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder="ACCESS NEURAL INTERFACE..." 
            style={{ 
              flex: 1, 
              margin: 0, 
              borderRadius: '12px', 
              padding: '16px 24px',
              background: '#000',
              border: '1px solid var(--panel-border)',
              fontSize: '1rem',
              letterSpacing: '0.05em',
              textTransform: 'uppercase'
            }}
            disabled={loading}
          />
          <button type="submit" className="btn btn-primary" style={{ 
            borderRadius: '12px', 
            width: '56px', 
            height: '56px', 
            padding: 0,
            boxShadow: '0 0 20px rgba(0, 229, 255, 0.3)'
          }} disabled={loading}>
            <Send size={24} />
          </button>
        </form>
        </div>
      </div>
    </div>
  );
}
