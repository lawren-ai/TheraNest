import React, { useState, useEffect, useRef } from 'react';
import { Send, MessageCircle, Loader2, Volume2 } from 'lucide-react';
import axios from 'axios';
import VoiceRecorder from './components/VoiceRecorder';
import VoiceSelector from './components/VoiceSelector';
import './App.css';

// Configure axios base URL
const api = axios.create({
  baseURL: 'http://127.0.0.1:8000/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

function App() {
  const [messages, setMessages] = useState([]);
  const [inputMessage, setInputMessage] = useState('');
  const [sessionId, setSessionId] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [sessionTitle, setSessionTitle] = useState('New Conversation');
  const [selectedVoice, setSelectedVoice] = useState('encouraging_elder');
  const [autoPlayAudio, setAutoPlayAudio] = useState(true);

  const messagesEndRef = useRef(null);
  const inputRef = useRef(null);
  const audioRef = useRef(null);

  // Auto-scroll to bottom when messages update
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  // Handle sending a message
  const sendMessage = async (e) => {
    e.preventDefault();
    if (!inputMessage.trim() || isLoading) return;

    const userMessage = inputMessage.trim();
    setInputMessage('');
    setIsLoading(true);

    const tempUserMsg = {
      id: Date.now(),
      role: 'user',
      content: userMessage,
      created_at: new Date().toISOString(),
    };
    setMessages(prev => [...prev, tempUserMsg]);

    try {
      const response = await api.post('/chat/', {
        message: userMessage,
        session_id: sessionId,
      });

      if (!sessionId) setSessionId(response.data.session_id);
      if (response.data.session_title) setSessionTitle(response.data.session_title);

      // Add AI response to messages
      setMessages(prev => [...prev, response.data.ai_response]);

      // Play TTS audio if enabled
      if (autoPlayAudio) {
        await playAudioResponse(response.data.ai_response.content);
      }

    } catch (error) {
      console.error('Error sending message:', error);
      const errorMsg = {
        id: Date.now() + 1,
        role: 'assistant',
        content: 'Omo, something don happen. Abeg try again small.',
        created_at: new Date().toISOString(),
      };
      setMessages(prev => [...prev, errorMsg]);
    } finally {
      setIsLoading(false);
      inputRef.current?.focus();
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage(e);
    }
  };

  const handleVoiceTranscription = (text) => {
    setInputMessage(text);
    // Optionally auto-send after transcription
    // sendMessage({ preventDefault: () => {} });
  };

  const playAudioResponse = async (text) => {
    try {
      const response = await api.post('/tts/', {
        text: text,
        voice_id: selectedVoice,
      }, { responseType: 'blob' });

      const audioBlob = new Blob([response.data], { type: 'audio/mpeg' });
      const audioUrl = URL.createObjectURL(audioBlob);

      if (audioRef.current) {
        audioRef.current.src = audioUrl;
        audioRef.current.play();
      }

    } catch (error) {
      console.error('Error playing audio:', error);
    }
  };

  const toggleAutoPlay = () => setAutoPlayAudio(!autoPlayAudio);

  const startNewSession = () => {
    setMessages([]);
    setSessionId(null);
    setSessionTitle('New Conversation');
    setInputMessage('');
    inputRef.current?.focus();
  };

  return (
    <div className="app-container">
      {/* Hidden audio player */}
      <audio ref={audioRef} style={{ display: 'none' }} />

      {/* Header */}
      <header className="app-header">
        <div className="header-content">
          <div className="header-left">
            <MessageCircle size={28} className="header-icon" />
            <div>
              <h1 className="app-title">Sports Therapy</h1>
              <p className="session-title">{sessionTitle}</p>
            </div>
          </div>
          <div className="header-right">
            <VoiceSelector
              selectedVoice={selectedVoice}
              onVoiceChange={setSelectedVoice}
            />
            <button
              onClick={toggleAutoPlay}
              className={`auto-play-btn ${autoPlayAudio ? 'active' : ''}`}
              title={autoPlayAudio ? 'Auto-play ON' : 'Auto-play OFF'}
            >
              <Volume2 size={18} />
            </button>
            <button onClick={startNewSession} className="new-chat-btn">
              New Chat
            </button>
          </div>
        </div>
      </header>

      {/* Messages */}
      <main className="messages-container">
        {messages.length === 0 ? (
          <div className="empty-state">
            <MessageCircle size={64} className="empty-icon" />
            <h2>Welcome to Sports Therapy</h2>
            <p>Your AI companion for mental wellness in sports</p>
            <div className="example-prompts">
              <button onClick={() => setInputMessage('I get match tomorrow, I dey nervous')}>
                "I get match tomorrow, I dey nervous"
              </button>
              <button onClick={() => setInputMessage('I don dey injured for 2 months, e dey pain me')}>
                "I don dey injured for 2 months"
              </button>
              <button onClick={() => setInputMessage('I dey feel burnt out from training')}>
                "I dey feel burnt out from training"
              </button>
            </div>
          </div>
        ) : (
          <div className="messages-list">
            {messages.map((msg) => (
              <div
                key={msg.id}
                className={`message ${msg.role === 'user' ? 'message-user' : 'message-assistant'}`}
              >
                <div className="message-content">
                  <div className="message-avatar">
                    {msg.role === 'user' ? '👤' : '🤖'}
                  </div>
                  <div className="message-text">
                    {msg.content}
                  </div>
                </div>
              </div>
            ))}

            {isLoading && (
              <div className="message message-assistant">
                <div className="message-content">
                  <div className="message-avatar">🤖</div>
                  <div className="message-text loading">
                    <Loader2 size={20} className="spinner" />
                    <span>Thinking...</span>
                  </div>
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>
        )}
      </main>

      {/* Input */}
      <footer className="input-container">
        <form onSubmit={sendMessage} className="input-form">
          <VoiceRecorder
            onTranscription={handleVoiceTranscription}
            disabled={isLoading}
          />
          <textarea
            ref={inputRef}
            value={inputMessage}
            onChange={(e) => setInputMessage(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Type or speak your message... (Press Enter to send)"
            className="message-input"
            rows={1}
            disabled={isLoading}
          />
          <button
            type="submit"
            disabled={!inputMessage.trim() || isLoading}
            className="send-button"
          >
            {isLoading ? <Loader2 size={20} className="spinner" /> : <Send size={20} />}
          </button>
        </form>
      </footer>
    </div>
  );
}

export default App;
