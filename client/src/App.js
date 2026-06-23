import React, { useState, useEffect } from "react";
import Auth from "./Auth";
import Chat from "./Chat";

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Check for token in localStorage first (persistent login)
    const token = localStorage.getItem("authToken");
    const urlParams = new URLSearchParams(window.location.search);

    if (token || urlParams.get("token")) {
      // Token exists in localStorage or URL
      if (urlParams.get("token")) {
        // Save token from URL to localStorage for persistence
        localStorage.setItem("authToken", urlParams.get("token"));
        // Clean up URL
        window.history.replaceState(
          {},
          document.title,
          window.location.pathname,
        );
      }
      setIsAuthenticated(true);
    }
    setLoading(false);
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen bg-gray-100">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading...</p>
        </div>
      </div>
    );
  }

  const handleLogout = () => {
    const userId = localStorage.getItem("userId");

    // Clear localStorage
    localStorage.removeItem("authToken");
    localStorage.removeItem("userId");
    localStorage.removeItem("patientName");
    localStorage.removeItem("mobileNumber");
    localStorage.removeItem("chatMessages");

    setIsAuthenticated(false);
  };

  return (
    <div className="app">
      {!isAuthenticated ? (
        <Auth setIsAuthenticated={setIsAuthenticated} />
      ) : (
        <Chat onLogout={handleLogout} />
      )}
    </div>
  );
}

export default App;
