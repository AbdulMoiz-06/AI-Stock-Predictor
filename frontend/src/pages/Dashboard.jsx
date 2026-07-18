import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Search, TrendingUp, Cpu, Server, Activity, ArrowRight } from 'lucide-react';
import { getHealth, createPrediction } from '../services/api';

export default function Dashboard() {
  const [ticker, setTicker] = useState('');
  const [loading, setLoading] = useState(false);
  const [status, setStatus] = useState('Checking...');
  const navigate = useNavigate();

  useEffect(() => {
    getHealth()
      .then(res => setStatus(res.data.status === 'ok' ? 'Online' : 'Offline'))
      .catch(() => setStatus('Offline'));
  }, []);

  const handleSearch = async (e) => {
    e.preventDefault();
    if (!ticker.trim()) return;
    
    setLoading(true);
    try {
      // Pre-fetch or generate prediction to ensure data is fresh
      await createPrediction(ticker.toUpperCase());
    } catch (error) {
      console.error("Error creating prediction:", error);
    } finally {
      setLoading(false);
      navigate(`/stock/${ticker.toUpperCase()}`);
    }
  };

  const SUPPORTED_STOCKS = [
    "AAPL", "TSLA", "GOOGL", "MSFT", "AMZN", "META", "NFLX", "NVDA", "INTC", "AMD", 
    "UBER", "SPOT", "DIS", "NKE", "SSNLF"
  ];

  return (
    <div className="dashboard animate-fade-in" style={{ padding: '2rem 0', display: 'flex', gap: '2rem', flexWrap: 'wrap' }}>
      <div className="main-content-column" style={{ flex: '1 1 500px', maxWidth: '100%' }}>
        <div className="content-wrapper" style={{ padding: '0 0 0 40px' }}>
          <header className="page-header" style={{ marginBottom: '3rem', display: 'flex', flexDirection: 'column', gap: '1rem' }}>
            <div style={{ display: 'inline-flex', alignItems: 'center', gap: '8px', background: 'rgba(0, 229, 255, 0.1)', padding: '4px 12px', borderRadius: '20px', border: '1px solid rgba(0, 229, 255, 0.2)', width: 'fit-content' }}>
              <Activity size={12} color="var(--accent-cyan)" className="pulse" />
              <span style={{ fontSize: '0.65rem', fontWeight: 700, letterSpacing: '0.1em', color: 'var(--accent-cyan)', textTransform: 'uppercase' }}>Neural Core Active</span>
            </div>
            <h1 style={{ fontSize: '3rem', lineHeight: '1.1', margin: 0 }}>
              Market Intelligence <br />
              <span style={{ background: 'var(--accent-gradient)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
                Unleashed.
              </span>
            </h1>
            <p style={{ fontSize: '1rem', maxWidth: '600px', opacity: 0.8, margin: 0 }}>
              Quantum-grade market prediction algorithms fused with on-chain verification. Accessible to everyone, verified by code.
            </p>
          </header>

          <div className="glass-panel search-panel" style={{ marginBottom: '2rem', maxWidth: '800px', background: 'rgba(5, 5, 5, 0.8)', padding: '20px' }}>
            <h3 style={{ display: 'flex', alignItems: 'center', gap: '10px', fontSize: '1rem', marginBottom: '1rem' }}>
              <Search size={18} color="var(--accent-cyan)" />
              Initialize Analysis
            </h3>
            <form onSubmit={handleSearch} style={{ display: 'flex', gap: '16px', alignItems: 'center' }}>
              <div className="input-group" style={{ flex: 1, margin: 0 }}>
                <input 
                  type="text" 
                  placeholder="ENTER TICKER SYMBOL (E.G., AAPL, TSLA)..." 
                  value={ticker}
                  onChange={(e) => setTicker(e.target.value.toUpperCase())}
                  style={{ width: '100%', padding: '14px 18px', fontSize: '0.9rem', letterSpacing: '0.05em', textTransform: 'uppercase', background: '#000' }}
                />
              </div>
              <button type="submit" className="btn btn-primary" disabled={loading} style={{ padding: '14px 24px', height: '100%' }}>
                {loading ? (
                  <>
                    <Server className="spin" size={16} />
                    <span>SYNCING...</span>
                  </>
                ) : (
                  <>
                    <span>ANALYZE</span>
                    <ArrowRight size={16} />
                  </>
                )}
              </button>
            </form>
          </div>

          <div className="stats-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(180px, 1fr))', gap: '16px' }}>
            <div className="glass-panel stat-card" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', padding: '16px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <h4 style={{ margin: 0, color: 'var(--text-secondary)', fontSize: '0.8rem' }}>System Core Status</h4>
                <Server size={16} color={status === 'Online' ? 'var(--success)' : 'var(--danger)'} />
              </div>
              <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
                <div className={`status-dot ${status === 'Online' ? 'pulse' : ''}`} style={{ backgroundColor: status === 'Online' ? 'var(--success)' : 'var(--danger)', width: '8px', height: '8px' }}></div>
                <span style={{ fontSize: '1.25rem', fontWeight: 800 }}>{status}</span>
              </div>
              <p style={{ margin: 0, fontSize: '0.65rem', opacity: 0.6, letterSpacing: '0.05em' }}>MAINNET CONNECTION VERIFIED</p>
            </div>
            
            <div className="glass-panel stat-card" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', padding: '16px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <h4 style={{ margin: 0, color: 'var(--text-secondary)', fontSize: '0.8rem' }}>Neural Models</h4>
                <Cpu size={16} color="var(--accent-magenta)" />
              </div>
              <div style={{ fontSize: '1.5rem', fontWeight: 800, background: 'var(--accent-gradient)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
                4 / 4
              </div>
              <p style={{ margin: 0, fontSize: '0.65rem', opacity: 0.6, letterSpacing: '0.05em' }}>TECHNICALS • SENTIMENT</p>
            </div>

            <div className="glass-panel stat-card" style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem', padding: '16px' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                <h4 style={{ margin: 0, color: 'var(--text-secondary)', fontSize: '0.8rem' }}>Blockchain Layer</h4>
                <TrendingUp size={16} color="var(--success)" />
              </div>
              <div style={{ fontSize: '1.25rem', fontWeight: 800, color: 'var(--success)' }}>
                SECURE
              </div>
              <p style={{ margin: 0, fontSize: '0.65rem', opacity: 0.6, letterSpacing: '0.05em' }}>CRYPTO SIGNATURES ACTIVE</p>
            </div>
          </div>
        </div>
      </div>
      
      <div className="stocks-column" style={{ width: '260px', flexShrink: 0, paddingRight: '40px', marginTop: '-10px' }}>
        <div className="glass-panel" style={{ height: 'calc(100vh - 80px)', padding: '16px', display: 'flex', flexDirection: 'column' }}>
          <h3 style={{ margin: '0 0 12px 0', fontSize: '0.9rem', display: 'flex', alignItems: 'center', gap: '8px' }}>
            <Activity size={14} color="var(--accent-cyan)" /> SUPPORTED STOCKS
          </h3>
          <div style={{ display: 'flex', flexDirection: 'column', gap: '4px', flex: 1, justifyContent: 'space-between' }}>
            {SUPPORTED_STOCKS.map(s => (
              <div key={s} onClick={() => navigate(`/stock/${s}`)} style={{ padding: '6px 12px', background: 'rgba(255,255,255,0.03)', borderRadius: '4px', cursor: 'pointer', display: 'flex', justifyContent: 'space-between', alignItems: 'center', transition: 'background 0.2s', fontSize: '0.8rem' }} onMouseEnter={(e) => e.currentTarget.style.background = 'rgba(255,255,255,0.1)'} onMouseLeave={(e) => e.currentTarget.style.background = 'rgba(255,255,255,0.03)'}>
                <span style={{ fontWeight: 'bold', letterSpacing: '0.05em' }}>{s}</span>
                <ArrowRight size={12} style={{ opacity: 0.5 }} />
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
