import React, { useState, useEffect } from 'react';
import { Volume2, ChevronDown } from 'lucide-react';
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://127.0.0.1:8000/api',
});

const VoiceSelector = ({ selectedVoice, onVoiceChange }) => {
  const [voices, setVoices] = useState({});
  const [isOpen, setIsOpen] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchVoices();
  }, []);

  const fetchVoices = async () => {
    try {
      const response = await api.get('/voices/');
      setVoices(response.data.voices);
      setLoading(false);
    } catch (error) {
      console.error('Error fetching voices:', error);
      setLoading(false);
    }
  };

  const handleVoiceSelect = (voiceId) => {
    onVoiceChange(voiceId);
    setIsOpen(false);
  };

  if (loading) {
    return <div className="voice-selector-loading">Loading voices...</div>;
  }

  const currentVoice = voices[selectedVoice];

  return (
    <div className="voice-selector">
      <button
        className="voice-selector-button"
        onClick={() => setIsOpen(!isOpen)}
      >
        <Volume2 size={18} />
        <span>{currentVoice?.name || 'Select Voice'}</span>
        <ChevronDown size={18} className={isOpen ? 'rotated' : ''} />
      </button>

      {isOpen && (
        <div className="voice-dropdown">
          {Object.entries(voices).map(([id, voice]) => (
            <div
              key={id}
              className={`voice-option ${selectedVoice === id ? 'active' : ''}`}
              onClick={() => handleVoiceSelect(id)}
            >
              <div className="voice-option-header">
                <span className="voice-name">{voice.name}</span>
                <span className="voice-gender">{voice.gender}</span>
              </div>
              <div className="voice-description">{voice.description}</div>
              <div className="voice-accent">{voice.accent}</div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default VoiceSelector;