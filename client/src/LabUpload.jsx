import React, { useState, useRef } from 'react';

export default function LabUpload({ userId, onUploadSuccess }) {
  const [file, setFile] = useState(null);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState('');
  const [messageType, setMessageType] = useState('');
  const fileInputRef = useRef(null);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      if (['application/pdf', 'text/plain'].includes(selectedFile.type) || selectedFile.name.endsWith('.pdf') || selectedFile.name.endsWith('.txt')) {
        setFile(selectedFile);
        setMessage('');
      } else {
        setMessage('Please upload a PDF or TXT file');
        setMessageType('error');
        setFile(null);
      }
    }
  };

  const handleUpload = async () => {
    if (!file) {
      setMessage('Please select a file first');
      setMessageType('error');
      return;
    }

    if (!userId) {
      setMessage('Please log in to upload lab reports');
      setMessageType('error');
      return;
    }

    setLoading(true);
    setMessage('');

    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('user_id', userId);

      const response = await fetch(`http://127.0.0.1:8000/api/lab/upload`, {
        method: 'POST',
        body: formData,
      });

      if (response.ok) {
        const data = await response.json();
        setMessage(`✅ Lab report uploaded successfully! Analysis: ${data.summary}`);
        setMessageType('success');
        setFile(null);
        fileInputRef.current.value = '';
        
        if (onUploadSuccess) {
          onUploadSuccess(data);
        }
      } else {
        const error = await response.json();
        setMessage(`❌ Upload failed: ${error.detail || 'Unknown error'}`);
        setMessageType('error');
      }
    } catch (err) {
      setMessage(`❌ Error: ${err.message}`);
      setMessageType('error');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-4 bg-gradient-to-r from-blue-50 to-cyan-50 rounded-lg border border-blue-200">
      <h3 className="text-lg font-semibold text-blue-900 mb-4">📋 Upload Lab Report</h3>
      
      <div className="space-y-4">
        <div className="flex items-center gap-3">
          <label className="flex-1">
            <input
              ref={fileInputRef}
              type="file"
              accept=".pdf,.txt"
              onChange={handleFileChange}
              disabled={loading}
              className="block w-full text-sm text-gray-500
                file:mr-4 file:py-2 file:px-4
                file:rounded file:border-0
                file:text-sm file:font-semibold
                file:bg-blue-50 file:text-blue-700
                hover:file:bg-blue-100
                disabled:opacity-50"
            />
          </label>
        </div>

        {file && (
          <p className="text-sm text-gray-600">
            Selected: <span className="font-semibold text-green-600">{file.name}</span>
          </p>
        )}

        {message && (
          <p className={`text-sm px-3 py-2 rounded ${
            messageType === 'success' 
              ? 'bg-green-100 text-green-700' 
              : 'bg-red-100 text-red-700'
          }`}>
            {message}
          </p>
        )}

        <button
          onClick={handleUpload}
          disabled={loading || !file}
          className="w-full py-2 px-4 bg-blue-600 text-white font-semibold rounded-lg
            hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed
            transition-colors"
        >
          {loading ? '⏳ Uploading...' : '📤 Upload & Analyze'}
        </button>

        <p className="text-xs text-gray-500">
          ℹ️ Supported formats: PDF, TXT. Max 10MB. Your lab results will be analyzed for abnormal values.
        </p>
      </div>
    </div>
  );
}
