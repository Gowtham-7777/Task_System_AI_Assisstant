import React, { useState, useEffect } from "react";
import { authAPI } from "./api";
import LoginPage from "./pages/LoginPage";
import TaskPage from "./pages/TaskPage";
import "./App.css";

function App() {
  const [isLoggedIn, setIsLoggedIn] = useState(authAPI.isLoggedIn());

  useEffect(() => {
    // Auto-login with test credentials if not already logged in
    if (!isLoggedIn && !authAPI.isLoggedIn()) {
      authAPI.login("testuser", "testpass123");
      setIsLoggedIn(true);
    }
  }, [isLoggedIn]);

  const handleLoginSuccess = () => {
    setIsLoggedIn(true);
  };

  const handleLogout = () => {
    authAPI.logout();
    setIsLoggedIn(false);
  };

  return (
    <div className="app">
      {!isLoggedIn ? (
        <LoginPage onLoginSuccess={handleLoginSuccess} />
      ) : (
        <TaskPage onLogout={handleLogout} />
      )}
    </div>
  );
}

export default App;
