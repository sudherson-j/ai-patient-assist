import React, { useState, useRef, useEffect } from 'react';

export default function Chat({ onLogout }) {
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [loading, setLoading] = useState(false);
  const [initialLoading, setInitialLoading] = useState(true);
  const [fileLoading, setFileLoading] = useState(false);
  const [selectedFile, setSelectedFile] = useState(null);
  const [isListening, setIsListening] = useState(false);
  const messagesEndRef = useRef(null);
  const fileInputRef = useRef(null);
  const recognitionRef = useRef(null);
  const [userName] = useState(() => {
    return localStorage.getItem('patientName') || 'Patient';
  });
  const [mobileNumber] = useState(() => {
    return localStorage.getItem('mobileNumber') || '';
  });
  const [userId] = useState(() => {
    return localStorage.getItem('userId') || null;
  });

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Load conversation history from backend on mount
  useEffect(() => {
    const loadConversationHistory = async () => {
      if (!userId) {
        setInitialLoading(false);
        // No user ID, show initial greeting
        setMessages([
          {
            id: 1,
            type: 'bot',
            text: `Hello ${userName}! 👋 Welcome to MedCare Patient Assistant. I can help you with:\n\n• General health questions\n• Medical procedures and preparation guidelines\n• Appointment scheduling\n• Hospital policies and guidelines\n• Lab report analysis\n\nWhat can I assist you with today?`,
            timestamp: new Date()
          }
        ]);
        return;
      }

      try {
        const response = await fetch(`http://127.0.0.1:8000/api/conversation/history/${userId}`);
        const data = await response.json();
        
        if (data.messages && data.messages.length > 0) {
          // Convert backend format to UI format
          const loadedMessages = data.messages.map((msg, idx) => ({
            id: idx + 1,
            type: msg.sender_type,
            text: msg.message_text,
            timestamp: new Date(msg.created_at)
          }));
          setMessages(loadedMessages);
        } else {
          // No history, show initial greeting
          setMessages([
            {
              id: 1,
              type: 'bot',
              text: `Hello ${userName}! 👋 Welcome to MedCare Patient Assistant. I can help you with:\n\n• General health questions\n• Medical procedures and preparation guidelines\n• Appointment scheduling\n• Hospital policies and guidelines\n• Lab report analysis\n\nWhat can I assist you with today?`,
              timestamp: new Date()
            }
          ]);
        }
      } catch (error) {
        console.error('Error loading conversation history:', error);
        // Fallback to initial greeting on error
        setMessages([
          {
            id: 1,
            type: 'bot',
            text: `Hello ${userName}! 👋 Welcome to MedCare Patient Assistant. I can help you with:\n\n• General health questions\n• Medical procedures and preparation guidelines\n• Appointment scheduling\n• Hospital policies and guidelines\n• Lab report analysis\n\nWhat can I assist you with today?`,
            timestamp: new Date()
          }
        ]);
      } finally {
        setInitialLoading(false);
      }
    };

    loadConversationHistory();
  }, [userId, userName]);

  // Initialize Web Speech API - just for recording
  useEffect(() => {
    // Check if browser supports getUserMedia (audio recording)
    const getMediaSupport = () => {
      return !!(navigator.mediaDevices && navigator.mediaDevices.getUserMedia);
    };

    if (!getMediaSupport()) {
      console.log('Audio recording not supported in this browser');
      return;
    }
  }, []);

  const handleSpeechToText = async () => {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) {
      alert('Audio recording not supported in your browser');
      return;
    }

    if (isListening) {
      // Stop recording
      if (recognitionRef.current && recognitionRef.current.mediaRecorder) {
        recognitionRef.current.mediaRecorder.stop();
      }
      setIsListening(false);
      return;
    }

    try {
      // Start recording
      setIsListening(true);
      const stream = await navigator.mediaDevices.getUserMedia({ 
        audio: {
          echoCancellation: true,
          noiseSuppression: true,
          autoGainControl: true,
        }
      });
      
      // Try to use WAV MIME type if available, otherwise use default
      const mimeTypes = [
        'audio/webm;codecs=opus',
        'audio/ogg',
        'audio/mp4',
        'audio/wav',
        'audio/webm'
      ];
      
      let selectedMimeType = '';
      for (let mimeType of mimeTypes) {
        if (MediaRecorder.isTypeSupported(mimeType)) {
          selectedMimeType = mimeType;
          break;
        }
      }
      
      const mediaRecorder = new MediaRecorder(stream, selectedMimeType ? { mimeType: selectedMimeType } : {});
      const audioChunks = [];

      mediaRecorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          audioChunks.push(event.data);
        }
      };

      mediaRecorder.onstop = async () => {
        // Stop all audio tracks
        stream.getTracks().forEach(track => track.stop());

        // Create audio blob
        const audioBlob = new Blob(audioChunks, { type: mediaRecorder.mimeType || 'audio/webm' });

        // Show user that audio is being processed
        setMessages(prev => [...prev, {
          id: prev.length + 1,
          type: 'bot',
          text: '🔄 Converting speech to text... Please wait.',
          timestamp: new Date()
        }]);

        // Send to backend for speech-to-text
        const formData = new FormData();
        formData.append('audio', audioBlob, 'recording.webm');
        formData.append('user_id', userId || '0');

        try {
          const response = await fetch('http://127.0.0.1:8000/api/speech/to-text', {
            method: 'POST',
            body: formData,
          });

          // Remove the "converting" message
          setMessages(prev => prev.slice(0, -1));

          if (response.ok) {
            const data = await response.json();
            setInputValue(prev => prev + (prev ? ' ' : '') + data.text);
          } else {
            const error = await response.json();
            setMessages(prev => [...prev, {
              id: prev.length + 1,
              type: 'bot',
              text: `❌ Speech-to-text failed: ${error.detail || 'Unknown error'}`,
              timestamp: new Date(),
              isError: true
            }]);
          }
        } catch (error) {
          console.error('Error sending audio:', error);
          setMessages(prev => prev.slice(0, -1));
          setMessages(prev => [...prev, {
            id: prev.length + 1,
            type: 'bot',
            text: '❌ Failed to send audio to server. Check your connection.',
            timestamp: new Date(),
            isError: true
          }]);
        } finally {
          setIsListening(false);
        }
      };

      // Record for max 30 seconds or until user stops
      mediaRecorder.start();
      recognitionRef.current = { 
        mediaRecorder, 
        stream,
        stop: () => {
          if (mediaRecorder.state !== 'inactive') {
            mediaRecorder.stop();
          }
        }
      };

      // Auto-stop after 30 seconds
      setTimeout(() => {
        if (mediaRecorder && mediaRecorder.state === 'recording') {
          mediaRecorder.stop();
        }
      }, 30000);

    } catch (error) {
      console.error('Error accessing microphone:', error);
      setMessages(prev => [...prev, {
        id: prev.length + 1,
        type: 'bot',
        text: `❌ Microphone access denied. Please check browser permissions in settings.`,
        timestamp: new Date(),
        isError: true
      }]);
      setIsListening(false);
    }
  };

  const handleFileSelect = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    // Validate file type
    if (!['application/pdf', 'text/plain'].includes(file.type) && !file.name.endsWith('.pdf') && !file.name.endsWith('.txt')) {
      setMessages(prev => [...prev, {
        id: prev.length + 1,
        type: 'bot',
        text: '❌ Please select a PDF or TXT file.',
        timestamp: new Date(),
        isError: true
      }]);
      return;
    }

    // Store the file for later upload
    setSelectedFile(file);
  };

  const handleUploadFile = async (file) => {
    if (!userId) {
      setMessages(prev => [...prev, {
        id: prev.length + 1,
        type: 'bot',
        text: '❌ Please log in to upload lab reports.',
        timestamp: new Date(),
        isError: true
      }]);
      return false;
    }

    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('user_id', userId);

      const response = await fetch('http://127.0.0.1:8000/api/lab/upload', {
        method: 'POST',
        body: formData,
      });

      if (response.ok) {
        const data = await response.json();
        return data;
      } else {
        const error = await response.json();
        setMessages(prev => [...prev, {
          id: prev.length + 1,
          type: 'bot',
          text: `❌ Upload failed: ${error.detail || 'Unknown error'}`,
          timestamp: new Date(),
          isError: true
        }]);
        return false;
      }
    } catch (err) {
      setMessages(prev => [...prev, {
        id: prev.length + 1,
        type: 'bot',
        text: `❌ Error: ${err.message}`,
        timestamp: new Date(),
        isError: true
      }]);
      return false;
    }
  };

  const handleSendMessage = async () => {
    // Check if only file selected (no text)
    if (!inputValue.trim() && !selectedFile) return;

    let updatedMessages = [...messages];
    let messageText = inputValue;

    setLoading(true);
    setFileLoading(true);

    try {
      // Step 1: Handle file upload if selected
      if (selectedFile) {
        const uploadUserMessage = {
          id: updatedMessages.length + 1,
          type: 'user',
          text: `📤 Uploading lab report: ${selectedFile.name}`,
          timestamp: new Date()
        };
        updatedMessages = [...updatedMessages, uploadUserMessage];
        setMessages(updatedMessages);

        const uploadResult = await handleUploadFile(selectedFile);
        
        if (uploadResult) {
          const uploadBotMessage = {
            id: updatedMessages.length + 1,
            type: 'bot',
            text: `✅ Lab report analyzed successfully!\n\n${uploadResult.summary}`,
            timestamp: new Date()
          };
          updatedMessages = [...updatedMessages, uploadBotMessage];
          setMessages(updatedMessages);

          // Save upload messages
          if (userId) {
            try {
              await fetch('http://127.0.0.1:8000/api/conversation/save', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                  user_id: userId,
                  message_text: uploadUserMessage.text,
                  sender_type: 'user'
                })
              });
              await fetch('http://127.0.0.1:8000/api/conversation/save', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                  user_id: userId,
                  message_text: uploadBotMessage.text,
                  sender_type: 'bot'
                })
              });
            } catch (error) {
              console.error('Error saving upload messages:', error);
            }
          }
        }

        // Clear selected file
        setSelectedFile(null);
        fileInputRef.current.value = '';
      }

      // Step 2: Handle text message if provided
      if (messageText.trim()) {
        const userMessage = {
          id: updatedMessages.length + 1,
          type: 'user',
          text: messageText,
          timestamp: new Date()
        };

        updatedMessages = [...updatedMessages, userMessage];
        setMessages(updatedMessages);
        setInputValue('');

        // Save user message to backend
        if (userId) {
          try {
            await fetch('http://127.0.0.1:8000/api/conversation/save', {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({
                user_id: userId,
                message_text: messageText,
                sender_type: 'user'
              })
            });
          } catch (error) {
            console.error('Error saving user message:', error);
          }
        }

        try {
          const response = await fetch('http://localhost:8000/api/chat', {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json',
            },
            body: JSON.stringify({
              query: messageText,
              patient_name: userName,
              mobile_number: mobileNumber,
              // Send last 10 messages as history for context-aware responses
              history: updatedMessages.slice(-10).map(m => ({
                role: m.type === 'user' ? 'user' : 'bot',
                text: m.text
              }))
            })
          });

          if (!response.ok) {
            throw new Error('Failed to get response');
          }

          const data = await response.json();
          
          const botMessage = {
            id: updatedMessages.length + 1,
            type: 'bot',
            text: data.response || 'I could not process your request. Please try again.',
            timestamp: new Date()
          };

          const finalMessages = [...updatedMessages, botMessage];
          setMessages(finalMessages);

          // Save bot message to backend
          if (userId) {
            try {
              await fetch('http://127.0.0.1:8000/api/conversation/save', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                  user_id: userId,
                  message_text: botMessage.text,
                  sender_type: 'bot'
                })
              });
            } catch (error) {
              console.error('Error saving bot message:', error);
            }
          }
        } catch (error) {
          console.error('Error:', error);
          const errorMessage = {
            id: updatedMessages.length + 1,
            type: 'bot',
            text: `I'm having trouble connecting to the server. Please try again later.`,
            timestamp: new Date(),
            isError: true
          };
          setMessages(prev => [...prev, errorMessage]);
        }
      }
    } finally {
      setLoading(false);
      setFileLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  const handleLogoutClick = () => {
    if (window.confirm('Are you sure you want to logout?')) {
      onLogout();
    }
  };

  return (
    <div className="flex flex-col h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 to-purple-700 text-white shadow-lg p-4 md:p-6">
        <div className="max-w-6xl mx-auto flex justify-between items-center">
          <div>
            <h2 className="text-2xl md:text-3xl font-bold">🏥 MedCare Assistant</h2>
            <p className="text-blue-100 text-sm">Hello, {userName}! Your health companion is ready to help.</p>
          </div>
          <button
            onClick={handleLogoutClick}
            className="bg-white text-purple-700 hover:bg-blue-50 font-semibold px-6 py-2 rounded-lg transition-all duration-300 transform hover:scale-105"
          >
            🚪 Logout
          </button>
        </div>
      </div>

      {/* Messages Container */}
      <div className="flex-1 overflow-y-auto p-4 md:p-6 max-w-6xl mx-auto w-full">
        <div className="space-y-4">
          {messages.map((msg) => (
            <div
              key={msg.id}
              className={`flex ${msg.type === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`flex gap-3 max-w-2xl ${
                  msg.type === 'user' ? 'flex-row-reverse' : 'flex-row'
                }`}
              >
                {/* Avatar */}
                <div
                  className={`w-10 h-10 md:w-12 md:h-12 rounded-full flex items-center justify-center text-lg md:text-2xl flex-shrink-0 ${
                    msg.type === 'user'
                      ? 'bg-purple-500 text-white'
                      : 'bg-blue-500 text-white'
                  }`}
                >
                  {msg.type === 'user' ? '👤' : '🏥'}
                </div>

                {/* Message Content */}
                <div>
                  <div
                    className={`px-4 py-3 rounded-2xl ${
                      msg.type === 'user'
                        ? 'bg-purple-500 text-white rounded-br-none'
                        : msg.isError
                        ? 'bg-red-100 text-red-800 border border-red-300 rounded-bl-none'
                        : 'bg-white text-gray-900 border border-gray-200 rounded-bl-none shadow-sm'
                    }`}
                  >
                    <p className="text-sm md:text-base whitespace-pre-wrap leading-relaxed">
                      {msg.text}
                    </p>
                  </div>
                  <p className="text-xs text-gray-500 mt-1 px-2">
                    {msg.timestamp.toLocaleTimeString([], {
                      hour: '2-digit',
                      minute: '2-digit'
                    })}
                  </p>
                </div>
              </div>
            </div>
          ))}

          {/* Typing Indicator */}
          {loading && (
            <div className="flex justify-start">
              <div className="flex gap-3">
                <div className="w-10 h-10 md:w-12 md:h-12 rounded-full bg-blue-500 text-white flex items-center justify-center text-lg md:text-2xl">
                  🏥
                </div>
                <div className="flex items-center space-x-2 bg-white border border-gray-200 px-4 py-3 rounded-2xl rounded-bl-none shadow-sm">
                  <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce"></div>
                  <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                  <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                </div>
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>
      </div>

      {/* Quick Actions */}
      <div className="bg-white border-t border-gray-200 p-4">
        <div className="max-w-6xl mx-auto">
          <p className="text-xs text-gray-600 mb-3 font-semibold">Quick questions:</p>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
            <button
              onClick={() => setInputValue('What tests require fasting?')}
              className="text-left px-3 py-2 bg-blue-50 hover:bg-blue-100 text-blue-700 text-xs md:text-sm font-medium rounded-lg transition-colors"
            >
              🔬 Fasting Tests
            </button>
            <button
              onClick={() => setInputValue('How do I book an appointment?')}
              className="text-left px-3 py-2 bg-green-50 hover:bg-green-100 text-green-700 text-xs md:text-sm font-medium rounded-lg transition-colors"
            >
              📅 Book Appointment
            </button>
            <button
              onClick={() => setInputValue('Can you analyze my lab report?')}
              className="text-left px-3 py-2 bg-yellow-50 hover:bg-yellow-100 text-yellow-700 text-xs md:text-sm font-medium rounded-lg transition-colors"
            >
              🧪 Lab Analysis
            </button>
            <button
              onClick={() => setInputValue('What is ECG procedure?')}
              className="text-left px-3 py-2 bg-red-50 hover:bg-red-100 text-red-700 text-xs md:text-sm font-medium rounded-lg transition-colors"
            >
              ❤️ ECG Guide
            </button>
          </div>
        </div>
      </div>

      {/* Input Area */}
      <div className="bg-white border-t border-gray-200 p-4 md:p-6">
        <div className="max-w-6xl mx-auto">
          {/* Selected File Display */}
          {selectedFile && (
            <div className="mb-3 p-2 bg-green-50 border border-green-200 rounded-lg flex justify-between items-center">
              <span className="text-sm text-green-700">📎 {selectedFile.name}</span>
              <button
                onClick={() => {
                  setSelectedFile(null);
                  fileInputRef.current.value = '';
                }}
                className="text-xs text-green-600 hover:text-green-800 font-semibold"
              >
                Remove
              </button>
            </div>
          )}
          <div className="flex gap-3">
            <textarea
              className="flex-1 px-4 py-3 border-2 border-gray-300 rounded-lg focus:outline-none focus:border-blue-500 focus:ring-3 focus:ring-blue-200 resize-none disabled:bg-gray-100"
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Ask me about health, procedures, appointments... or upload lab reports"
              disabled={loading || fileLoading}
              rows="3"
            />
            <div className="flex flex-col gap-2">
              <button
                onClick={handleSendMessage}
                disabled={loading || fileLoading || (!inputValue.trim() && !selectedFile)}
                className="bg-gradient-to-r from-blue-600 to-purple-700 hover:from-blue-700 hover:to-purple-800 disabled:from-gray-400 disabled:to-gray-500 text-white font-bold px-4 py-3 rounded-lg transition-all duration-300 transform hover:scale-105 disabled:scale-100 flex items-center justify-center whitespace-nowrap"
              >
                {loading || fileLoading ? '⏳' : '📤'}
              </button>
              <label className="cursor-pointer">
                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".pdf,.txt"
                  onChange={handleFileSelect}
                  disabled={fileLoading || loading}
                  className="hidden"
                />
                <button
                  onClick={() => fileInputRef.current?.click()}
                  disabled={fileLoading || loading}
                  className="bg-gradient-to-r from-green-600 to-emerald-700 hover:from-green-700 hover:to-emerald-800 disabled:from-gray-400 disabled:to-gray-500 text-white font-bold px-4 py-3 rounded-lg transition-all duration-300 transform hover:scale-105 disabled:scale-100 flex items-center justify-center whitespace-nowrap"
                >
                  {fileLoading ? '⏳' : '�'}
                </button>              </label>
              <button
                onClick={handleSpeechToText}
                disabled={loading}
                className={`font-bold px-4 py-3 rounded-lg transition-all duration-300 transform hover:scale-105 disabled:scale-100 flex items-center justify-center whitespace-nowrap ${
                  isListening
                    ? 'bg-gradient-to-r from-red-600 to-pink-700 hover:from-red-700 hover:to-pink-800'
                    : 'bg-gradient-to-r from-orange-600 to-amber-700 hover:from-orange-700 hover:to-amber-800 disabled:from-gray-400 disabled:to-gray-500'
                } text-white`}
              >
                {isListening ? '🎤 (listening)' : '🎤'}
              </button>
            </div>
          </div>
          <p className="text-xs text-gray-600 mt-2">
            💡 Tip: Use 🎤 to speak, 📎 to upload, or type to chat. Press 📤 to send.
          </p>
        </div>
      </div>
    </div>
  );
}
