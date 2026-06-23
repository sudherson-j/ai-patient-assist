import React, { useState } from 'react';

export default function AuthPage({ setIsAuthenticated }) {
  const [authMode, setAuthMode] = useState('login'); // login, signup, forgot

  const handleSwitchMode = (mode) => {
    setAuthMode(mode);
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-600 to-purple-700 flex items-center justify-center p-4 relative overflow-hidden">
      {/* Animated Background Shapes */}
      <div className="absolute top-0 left-0 w-96 h-96 bg-white rounded-full opacity-10 -translate-x-1/2 -translate-y-1/2 animate-float"></div>
      <div className="absolute bottom-0 right-0 w-72 h-72 bg-white rounded-full opacity-10 translate-x-1/2 translate-y-1/2 animate-bounce"></div>

      {authMode === 'login' && <LoginForm onSwitchMode={handleSwitchMode} setIsAuthenticated={setIsAuthenticated} />}
      {authMode === 'signup' && <SignupForm onSwitchMode={handleSwitchMode} />}
      {authMode === 'forgot' && <ForgotPasswordForm onSwitchMode={handleSwitchMode} />}
    </div>
  );
}

function LoginForm({ onSwitchMode, setIsAuthenticated }) {
  const [mobileNumber, setMobileNumber] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleLogin = async (e) => {
    e.preventDefault();
    setError('');
    setLoading(true);

    if (!mobileNumber || !password) {
      setError('Please fill in all fields');
      setLoading(false);
      return;
    }

    if (!/^\d{10,15}$/.test(mobileNumber.replace(/\D/g, ''))) {
      setError('Please enter a valid mobile number (10-15 digits)');
      setLoading(false);
      return;
    }

    try {
      const response = await fetch('http://127.0.0.1:8000/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ mobile_number: mobileNumber, password })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Login failed');
      }

      // Store authentication info in localStorage
      const token = 'token_' + Date.now();
      localStorage.setItem('authToken', token);
      localStorage.setItem('userId', data.user_id);
      localStorage.setItem('mobileNumber', mobileNumber);
      localStorage.setItem('patientName', data.full_name);
      localStorage.setItem('chatMessages', JSON.stringify([])); // Reset messages for new session
      
      setIsAuthenticated(true);
    } catch (err) {
      setError('Login failed: ' + err.message);
      setLoading(false);
    }
  };

  return (
    <div className="bg-white rounded-2xl shadow-2xl p-8 md:p-12 max-w-md w-full z-10 transform transition-all duration-300 hover:shadow-3xl animate-fadeIn">
      <div className="text-center mb-8">
        <h1 className="text-3xl md:text-4xl font-bold text-gray-900 mb-2">MedCare</h1>
        <p className="text-gray-600 text-sm md:text-base">Patient Health Assistant</p>
      </div>

      <form onSubmit={handleLogin} className="space-y-5">
        <div className="space-y-2">
          <label className="block text-gray-800 font-semibold text-sm">📱 Mobile Number</label>
          <input
            type="tel"
            placeholder="+1 (555) 123-4567"
            value={mobileNumber}
            onChange={(e) => setMobileNumber(e.target.value)}
            disabled={loading}
            className="w-full px-4 py-3 border-2 border-gray-300 rounded-lg focus:outline-none focus:border-blue-500 focus:ring-3 focus:ring-blue-200 disabled:bg-gray-100"
          />
        </div>

        <div className="space-y-2">
          <label className="block text-gray-800 font-semibold text-sm">🔐 Password</label>
          <input
            type="password"
            placeholder="Enter your password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            disabled={loading}
            className="w-full px-4 py-3 border-2 border-gray-300 rounded-lg focus:outline-none focus:border-blue-500 focus:ring-3 focus:ring-blue-200 disabled:bg-gray-100"
          />
        </div>

        {error && (
          <div className="bg-red-50 text-red-700 px-4 py-3 rounded-lg border-l-4 border-red-500 text-sm">
            ⚠️ {error}
          </div>
        )}

        <button
          type="submit"
          disabled={loading}
          className="w-full bg-gradient-to-r from-blue-600 to-purple-700 hover:from-blue-700 hover:to-purple-800 text-white font-bold py-3 rounded-lg transition-all duration-300 transform hover:scale-105 disabled:scale-100 mt-6 shadow-lg"
        >
          {loading ? '⏳ Logging in...' : '🔓 Login'}
        </button>
      </form>

      <div className="mt-6 space-y-3 text-center border-t border-gray-200 pt-6">
        <p className="text-sm text-gray-700">
          Don't have an account?{' '}
          <button
            onClick={() => onSwitchMode('signup')}
            className="text-blue-600 font-semibold hover:text-blue-700 transition-colors"
          >
            Sign up
          </button>
        </p>
        <p className="text-sm text-gray-700">
          Forgot password?{' '}
          <button
            onClick={() => onSwitchMode('forgot')}
            className="text-blue-600 font-semibold hover:text-blue-700 transition-colors"
          >
            Reset here
          </button>
        </p>
        <p className="text-xs text-gray-500 italic">💡 Demo: Any phone/password works</p>
      </div>
    </div>
  );
}

function SignupForm({ onSwitchMode }) {
  const [formData, setFormData] = useState({
    fullName: '',
    mobileNumber: '',
    email: '',
    dateOfBirth: '',
    password: '',
    confirmPassword: ''
  });
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData(prev => ({
      ...prev,
      [name]: value
    }));
  };

  const handleSignup = async (e) => {
    e.preventDefault();
    setError('');

    // Validation
    if (!formData.fullName || !formData.mobileNumber || !formData.email || !formData.dateOfBirth || !formData.password || !formData.confirmPassword) {
      setError('Please fill in all fields');
      return;
    }

    if (!/^\d{10,15}$/.test(formData.mobileNumber.replace(/\D/g, ''))) {
      setError('Please enter a valid mobile number');
      return;
    }

    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(formData.email)) {
      setError('Please enter a valid email');
      return;
    }

    if (formData.password.length < 6) {
      setError('Password must be at least 6 characters');
      return;
    }

    if (formData.password !== formData.confirmPassword) {
      setError('Passwords do not match');
      return;
    }

    setLoading(true);
    try {
      const response = await fetch('http://127.0.0.1:8000/api/auth/signup', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          full_name: formData.fullName,
          mobile_number: formData.mobileNumber,
          email: formData.email,
          date_of_birth: formData.dateOfBirth,
          password: formData.password
        })
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Signup failed');
      }

      alert('✓ Account created successfully! Please login.');
      setLoading(false);
      onSwitchMode('login');
    } catch (err) {
      setError('Signup failed: ' + err.message);
      setLoading(false);
    }
  };

  return (
    <div className="bg-white rounded-2xl shadow-2xl p-8 md:p-12 max-w-md w-full z-10 transform transition-all duration-300 hover:shadow-3xl animate-fadeIn max-h-96 overflow-y-auto">
      <div className="text-center mb-6">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Create Account</h1>
        <p className="text-gray-600 text-sm">Join MedCare today</p>
      </div>

      <form onSubmit={handleSignup} className="space-y-3">
        <div className="space-y-1">
          <label className="block text-gray-800 font-semibold text-xs">👤 Full Name</label>
          <input
            type="text"
            name="fullName"
            placeholder="John Doe"
            value={formData.fullName}
            onChange={handleChange}
            disabled={loading}
            className="w-full px-3 py-2 border-2 border-gray-300 rounded-lg text-sm focus:outline-none focus:border-blue-500"
          />
        </div>

        <div className="space-y-1">
          <label className="block text-gray-800 font-semibold text-xs">📱 Mobile</label>
          <input
            type="tel"
            name="mobileNumber"
            placeholder="+1 (555) 123-4567"
            value={formData.mobileNumber}
            onChange={handleChange}
            disabled={loading}
            className="w-full px-3 py-2 border-2 border-gray-300 rounded-lg text-sm focus:outline-none focus:border-blue-500"
          />
        </div>

        <div className="space-y-1">
          <label className="block text-gray-800 font-semibold text-xs">✉️ Email</label>
          <input
            type="email"
            name="email"
            placeholder="john@example.com"
            value={formData.email}
            onChange={handleChange}
            disabled={loading}
            className="w-full px-3 py-2 border-2 border-gray-300 rounded-lg text-sm focus:outline-none focus:border-blue-500"
          />
        </div>

        <div className="space-y-1">
          <label className="block text-gray-800 font-semibold text-xs">📅 Date of Birth</label>
          <input
            type="date"
            name="dateOfBirth"
            value={formData.dateOfBirth}
            onChange={handleChange}
            disabled={loading}
            className="w-full px-3 py-2 border-2 border-gray-300 rounded-lg text-sm focus:outline-none focus:border-blue-500"
          />
        </div>

        <div className="space-y-1">
          <label className="block text-gray-800 font-semibold text-xs">🔐 Password</label>
          <input
            type="password"
            name="password"
            placeholder="Min. 6 characters"
            value={formData.password}
            onChange={handleChange}
            disabled={loading}
            className="w-full px-3 py-2 border-2 border-gray-300 rounded-lg text-sm focus:outline-none focus:border-blue-500"
          />
        </div>

        <div className="space-y-1">
          <label className="block text-gray-800 font-semibold text-xs">🔐 Confirm Password</label>
          <input
            type="password"
            name="confirmPassword"
            placeholder="Confirm password"
            value={formData.confirmPassword}
            onChange={handleChange}
            disabled={loading}
            className="w-full px-3 py-2 border-2 border-gray-300 rounded-lg text-sm focus:outline-none focus:border-blue-500"
          />
        </div>

        {error && (
          <div className="bg-red-50 text-red-700 px-3 py-2 rounded-lg border-l-4 border-red-500 text-xs">
            ⚠️ {error}
          </div>
        )}

        <button
          type="submit"
          disabled={loading}
          className="w-full bg-gradient-to-r from-blue-600 to-purple-700 text-white font-bold py-2 rounded-lg text-sm transition-all mt-4 disabled:opacity-50"
        >
          {loading ? '⏳ Creating...' : '✅ Create Account'}
        </button>
      </form>

      <div className="mt-4 text-center border-t border-gray-200 pt-4">
        <button
          onClick={() => onSwitchMode('login')}
          className="text-blue-600 font-semibold text-sm hover:text-blue-700"
        >
          Already have an account? Login
        </button>
      </div>
    </div>
  );
}

function ForgotPasswordForm({ onSwitchMode }) {
  const [step, setStep] = useState(1);
  const [mobileNumber, setMobileNumber] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleStep1 = async (e) => {
    e.preventDefault();
    setError('');

    if (!mobileNumber) {
      setError('Please enter your mobile number');
      return;
    }

    if (!/^\d{10,15}$/.test(mobileNumber.replace(/\D/g, ''))) {
      setError('Please enter a valid mobile number');
      return;
    }

    setLoading(true);
    setTimeout(() => {
      setLoading(false);
      setStep(2);
      alert('Demo: Password reset link sent!');
      onSwitchMode('login');
    }, 1000);
  };

  return (
    <div className="bg-white rounded-2xl shadow-2xl p-8 md:p-12 max-w-md w-full z-10 transform transition-all duration-300 hover:shadow-3xl animate-fadeIn">
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Reset Password</h1>
        <p className="text-gray-600 text-sm">Recover your account</p>
      </div>

      <form onSubmit={handleStep1} className="space-y-5">
        <div className="space-y-2">
          <label className="block text-gray-800 font-semibold text-sm">📱 Mobile Number</label>
          <input
            type="tel"
            placeholder="+1 (555) 123-4567"
            value={mobileNumber}
            onChange={(e) => setMobileNumber(e.target.value)}
            disabled={loading}
            className="w-full px-4 py-3 border-2 border-gray-300 rounded-lg focus:outline-none focus:border-blue-500"
          />
        </div>

        {error && (
          <div className="bg-red-50 text-red-700 px-4 py-3 rounded-lg border-l-4 border-red-500 text-sm">
            ⚠️ {error}
          </div>
        )}

        <button
          type="submit"
          disabled={loading}
          className="w-full bg-gradient-to-r from-blue-600 to-purple-700 text-white font-bold py-3 rounded-lg transition-all mt-6"
        >
          {loading ? '⏳ Sending...' : '📧 Send Reset Link'}
        </button>
      </form>

      <div className="mt-6 text-center border-t border-gray-200 pt-6">
        <button
          onClick={() => onSwitchMode('login')}
          className="text-blue-600 font-semibold hover:text-blue-700"
        >
          Back to Login
        </button>
      </div>
    </div>
  );
}
