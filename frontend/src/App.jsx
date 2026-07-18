import React from 'react';
import { BrowserRouter as Router, Routes, Route, NavLink } from 'react-router-dom';
import { Home, LineChart, MessageSquare, Shield, Activity, Cpu } from 'lucide-react';
import Dashboard from './pages/Dashboard';
import StockDetail from './pages/StockDetail';
import Chatbot from './pages/Chatbot';
import BlockchainLog from './pages/BlockchainLog';
import './App.css';

function App() {
  return (
    <Router>
      <div className="app-container">
        <Sidebar />
        <main className="main-content">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/stock/:ticker" element={<StockDetail />} />
            <Route path="/chat" element={<Chatbot />} />
            <Route path="/blockchain" element={<BlockchainLog />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

function Sidebar() {
  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <Activity className="brand-icon" size={32} color="var(--accent-cyan)" />
        <h2>PREDICTOR</h2>
      </div>
      <nav className="sidebar-nav">
        <NavLink to="/" className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'} end>
          <Home size={20} />
          <span>DASHBOARD</span>
        </NavLink>
        <NavLink to="/stock/AAPL" className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>
          <LineChart size={20} />
          <span>MARKET ANALYSIS</span>
        </NavLink>
        <NavLink to="/chat" className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>
          <MessageSquare size={20} />
          <span>NEURAL CHAT</span>
        </NavLink>
        <NavLink to="/blockchain" className={({ isActive }) => isActive ? 'nav-link active' : 'nav-link'}>
          <Shield size={20} />
          <span>LEDGER STATUS</span>
        </NavLink>
      </nav>
      <div className="sidebar-footer">
        <div className="status-indicator">
          <div className="status-dot pulse"></div>
          <span>PROTOCOL_LIVE</span>
        </div>
      </div>
    </aside>
  );
}

export default App;
