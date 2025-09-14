import React, { useState, useRef, useEffect } from 'react';
import axios from 'axios';
import ReactMarkdown from 'react-markdown';
import { Mic, MicOff, Send, Volume2, VolumeX, Sparkles, User, Bot, RotateCcw, Trash2, Moon, Sun } from 'lucide-react';
import './App.css';

function App() {
  const [messages, setMessages] = useState([]);
  const [isRecording, setIsRecording] = useState(false);
  const [isProcessing, setIsProcessing] = useState(false);
  const [textInput, setTextInput] = useState('');
  const [currentAudio, setCurrentAudio] = useState(null);
  const [playingAudioUrl, setPlayingAudioUrl] = useState(null);
  const [sessionId, setSessionId] = useState(null);
  const [isDarkMode, setIsDarkMode] = useState(() => {
    // Check localStorage for saved theme preference
    const savedTheme = localStorage.getItem('darkMode');
    return savedTheme ? JSON.parse(savedTheme) : false;
  });
  const [messageQueue, setMessageQueue] = useState([]);
  const [pendingUserMessages, setPendingUserMessages] = useState([]);
  const mediaRecorderRef = useRef(null);
  const audioChunksRef = useRef([]);
  const messagesEndRef = useRef(null);

  const API_BASE_URL = 'http://localhost:8000';

  // Apply dark mode class on initial load
  useEffect(() => {
    if (isDarkMode) {
      document.body.classList.add('dark-mode');
    }
  }, []);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Save dark mode preference to localStorage
  useEffect(() => {
    localStorage.setItem('darkMode', JSON.stringify(isDarkMode));
    // Apply dark mode class to body
    if (isDarkMode) {
      document.body.classList.add('dark-mode');
    } else {
      document.body.classList.remove('dark-mode');
    }
  }, [isDarkMode]);

  const toggleDarkMode = () => {
    setIsDarkMode(!isDarkMode);
  };

  const clearConversation = async () => {
    try {
      if (sessionId) {
        await axios.delete(`${API_BASE_URL}/conversations/${sessionId}`);
      }
      setMessages([]);
      setSessionId(null);
    } catch (error) {
      console.error('Error clearing conversation:', error);
    }
  };

  const newConversation = () => {
    setMessages([]);
    setSessionId(null);
  };

  const startRecording = async () => {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorderRef.current = new MediaRecorder(stream);
      audioChunksRef.current = [];

      mediaRecorderRef.current.ondataavailable = (event) => {
        audioChunksRef.current.push(event.data);
      };

      mediaRecorderRef.current.onstop = async () => {
        const audioBlob = new Blob(audioChunksRef.current, { type: 'audio/wav' });
        await processAudio(audioBlob);
        stream.getTracks().forEach(track => track.stop());
      };

      mediaRecorderRef.current.start();
      setIsRecording(true);
    } catch (error) {
      console.error('Error starting recording:', error);
      alert('Error accessing microphone. Please check permissions.');
    }
  };

  const stopRecording = () => {
    if (mediaRecorderRef.current && isRecording) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
      setIsProcessing(true);
    }
  };

  const processAudio = async (audioBlob) => {
    try {
      const formData = new FormData();
      formData.append('audio_file', audioBlob, 'recording.wav');

      // First, get just the transcription
      const transcriptionResponse = await axios.post(`${API_BASE_URL}/transcribe-audio`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data',
        },
      });

      const { transcription } = transcriptionResponse.data;

      // Add user message (transcription) immediately
      setMessages(prev => [...prev, {
        type: 'user',
        content: transcription,
        timestamp: new Date()
      }]);

      // Keep processing state for the bot response
      // Now process the transcription to get the chatbot response
      const responseData = await axios.post(`${API_BASE_URL}/process-text`, {
        message: transcription,
        session_id: sessionId
      }, {
        headers: {
          'Content-Type': 'application/json',
        },
      });

      const { response_text, audio_url, sources_used, session_id: newSessionId } = responseData.data;

      // Update session ID if we got a new one
      if (newSessionId && !sessionId) {
        setSessionId(newSessionId);
      }

      // Add bot response
      setMessages(prev => [...prev, {
        type: 'bot',
        content: response_text,
        audioUrl: audio_url ? `${API_BASE_URL}${audio_url}` : null,
        sources: sources_used,
        timestamp: new Date()
      }]);

    } catch (error) {
      console.error('Error processing audio:', error);
      setMessages(prev => [...prev, {
        type: 'bot',
        content: 'Sorry, I encountered an error processing your audio. Please try again.',
        timestamp: new Date()
      }]);
    } finally {
      setIsProcessing(false);
    }
  };

  const handleTextSubmit = async (e) => {
    e.preventDefault();
    if (!textInput.trim()) return;

    const userMessage = textInput.trim();
    setTextInput('');

    // If a message is being processed, add to pending messages (limit to 1)
    if (isProcessing) {
      // Only allow 1 pending message in the queue
      if (pendingUserMessages.length < 1) {
        setPendingUserMessages(prev => [...prev, userMessage]);
      }
      return;
    }

    // Add user message to UI immediately
    setMessages(prev => [...prev, {
      type: 'user',
      content: userMessage,
      timestamp: new Date()
    }]);

    setMessageQueue([userMessage]);
  };

  // Process message queue
  useEffect(() => {
    if (isProcessing || messageQueue.length === 0) return;

    const processNextMessage = async () => {
      setIsProcessing(true);
      const userMessage = messageQueue[0];
      try {
        const response = await axios.post(`${API_BASE_URL}/process-text`, {
          message: userMessage,
          session_id: sessionId
        }, {
          headers: {
            'Content-Type': 'application/json',
          },
        });
        const { response_text, audio_url, sources_used, session_id: newSessionId } = response.data;
        if (newSessionId && !sessionId) {
          setSessionId(newSessionId);
        }
        setMessages(prev => [...prev, {
          type: 'bot',
          content: response_text,
          audioUrl: audio_url ? `${API_BASE_URL}${audio_url}` : null,
          sources: sources_used,
          timestamp: new Date()
        }]);
      } catch (error) {
        console.error('Error processing text:', error);
        setMessages(prev => [...prev, {
          type: 'bot',
          content: 'Sorry, I encountered an error processing your message. Please try again.',
          timestamp: new Date()
        }]);
      } finally {
        // Remove the processed message from the queue
        setMessageQueue(prev => prev.slice(1));
        setIsProcessing(false);
      }
    };
    processNextMessage();
  }, [messageQueue, isProcessing, sessionId]);

  // Handle pending user messages after processing is complete
  useEffect(() => {
    if (!isProcessing && pendingUserMessages.length > 0) {
      // Add all pending messages to the main messages
      setMessages(prev => [
        ...prev,
        ...pendingUserMessages.map(msg => ({
          type: 'user',
          content: msg,
          timestamp: new Date()
        }))
      ]);
      
      // Add all pending messages to the queue for processing
      setMessageQueue(prev => [...prev, ...pendingUserMessages]);
      setPendingUserMessages([]);
    }
  }, [isProcessing, pendingUserMessages]);

  const playAudio = (audioUrl) => {
    if (currentAudio) {
      currentAudio.pause();
      setCurrentAudio(null);
      setPlayingAudioUrl(null);
    }

    const audio = new Audio(audioUrl);
    audio.onended = () => {
      setPlayingAudioUrl(null);
      setCurrentAudio(null);
    };
    audio.play();
    setCurrentAudio(audio);
    setPlayingAudioUrl(audioUrl);
  };

  const stopAudio = () => {
    if (currentAudio) {
      currentAudio.pause();
      setCurrentAudio(null);
      setPlayingAudioUrl(null);
    }
  };

  return (
    <div className={`app ${isDarkMode ? 'dark-mode' : ''}`}>
      <div className="app-container">
        {/* Header */}
        <header className="app-header">
          <div className="header-content">
            <div className="logo">
              <Sparkles className="logo-icon" />
              <span className="logo-text">Voice-Interactive Corporate Knowledge Assistant </span>
            </div>
            <div className="header-controls">
              <button 
                onClick={toggleDarkMode}
                className="control-button theme-toggle"
                title={isDarkMode ? "Switch to Light Mode" : "Switch to Dark Mode"}
              >
                {isDarkMode ? <Sun size={18} /> : <Moon size={18} />}
                <span>{isDarkMode ? 'Light' : 'Dark'}</span>
              </button>
              {sessionId && (
                <div className="conversation-controls">
                  <button 
                    onClick={newConversation}
                    className="control-button"
                    title="New Conversation"
                  >
                    <RotateCcw size={18} />
                    <span>New Chat</span>
                  </button>
                  <button 
                    onClick={clearConversation}
                    className="control-button clear-button"
                    title="Clear Conversation"
                  >
                    <Trash2 size={18} />
                    <span>Clear</span>
                  </button>
                </div>
              )}
            </div>
          </div>
        </header>

        {/* Main Content */}
        <main className="main-content">
          {messages.length === 0 ? (
            <div className="welcome-screen">
              <div className="welcome-content">
                <div className="welcome-icon">
                  <Sparkles size={48} />
                </div>
                <h1 className="welcome-title">Hello, I'm your AI assistant</h1>
                <p className="welcome-subtitle">
                  Ask me anything using voice or text. I can help with questions, provide information, and have conversations.
                </p>
              </div>
            </div>
          ) : (
            <div className="messages-container">
              {messages.map((message, index) => (
                <div key={index} className={`message ${message.type}`}>
                  <div className="message-avatar">
                    {message.type === 'user' ? <User size={20} /> : <Bot size={20} />}
                  </div>
                  <div className="message-content">
                    <div className="message-text">
                      {message.type === 'bot' ? (
                        <ReactMarkdown>{message.content}</ReactMarkdown>
                      ) : (
                        message.content
                      )}
                    </div>
                    {message.audioUrl && (
                      <div className="audio-controls">
                        <button
                          onClick={() => playingAudioUrl === message.audioUrl ? stopAudio() : playAudio(message.audioUrl)}
                          className="audio-button"
                        >
                          {playingAudioUrl === message.audioUrl ? <VolumeX size={16} /> : <Volume2 size={16} />}
                          {playingAudioUrl === message.audioUrl ? 'Stop' : 'Play Response'}
                        </button>
                      </div>
                    )}
                    {message.sources && message.sources.length > 0 && (
                      <div className="sources">
                        <small>Sources: {message.sources.join(', ')}</small>
                      </div>
                    )}
                  </div>
                </div>
              ))}
              
              {/* Show typing indicator for currently processing message */}
              {isProcessing && (
                <div className="message bot">
                  <div className="message-avatar">
                    <Bot size={20} />
                  </div>
                  <div className="message-content">
                    <div className="typing-indicator">
                      <span></span>
                      <span></span>
                      <span></span>
                    </div>
                  </div>
                </div>
              )}
              
              {/* Show pending user messages with typing indicators */}
              {pendingUserMessages.length > 0 && 
                pendingUserMessages.map((message, index) => (
                  <React.Fragment key={`pending-${index}`}>
                    <div className="message user">
                      <div className="message-avatar">
                        <User size={20} />
                      </div>
                      <div className="message-content">
                        <div className="message-text">{message}</div>
                      </div>
                    </div>
                    {/* Show typing indicator below each pending message */}
                    <div className="message bot">
                      <div className="message-avatar">
                        <Bot size={20} />
                      </div>
                      <div className="message-content">
                        <div className="typing-indicator">
                          <span></span>
                          <span></span>
                          <span></span>
                        </div>
                      </div>
                    </div>
                  </React.Fragment>
                ))
              }
              <div ref={messagesEndRef} />
            </div>
          )}
        </main>

        {/* Input Area */}
        <div className="input-area">
          <div className="input-container">
            <form onSubmit={handleTextSubmit} className="input-form">
              <input
                type="text"
                value={textInput}
                onChange={(e) => setTextInput(e.target.value)}
                placeholder={isProcessing && pendingUserMessages.length >= 1 ? "Please wait, queue is full..." : "Ask me anything..."}
                className="text-input"
                disabled={isProcessing && pendingUserMessages.length >= 1}
              />
              <div className="input-controls">
                <button
                  type="button"
                  onClick={isRecording ? stopRecording : startRecording}
                  className={`voice-button ${isRecording ? 'recording' : ''}`}
                  disabled={isProcessing && pendingUserMessages.length >= 1}
                >
                  {isRecording ? <MicOff size={20} /> : <Mic size={20} />}
                </button>
                <button
                  type="submit"
                  className="send-button"
                  disabled={!textInput.trim() || (isProcessing && pendingUserMessages.length >= 1)}
                >
                  <Send size={20} />
                </button>
              </div>
            </form>
          </div>
        </div>
      </div>
    </div>
  );
}

export default App;
