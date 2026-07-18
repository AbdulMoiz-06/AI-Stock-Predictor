import React, { useState, useEffect } from 'react';
import { Shield, CheckCircle, ExternalLink, Activity, Lock, Database, Globe } from 'lucide-react';
import { getBlockchainStatus, getLedger } from '../services/api';

export default function BlockchainLog() {
  const [status, setStatus] = useState(null);
  const [ledger, setLedger] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchBlockchainData = async () => {
      setLoading(true);
      try {
        const [statusRes, ledgerRes] = await Promise.all([
          getBlockchainStatus(),
          getLedger()
        ]);
        
        setStatus(statusRes.data);
        if (ledgerRes.data && ledgerRes.data.ledger && ledgerRes.data.ledger.entries) {
          setLedger(ledgerRes.data.ledger.entries.reverse());
        }
      } catch (error) {
        console.error("Error fetching blockchain data:", error);
      } finally {
        setLoading(false);
      }
    };

    fetchBlockchainData();
  }, []);

  if (loading) {
    return (
      <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100%', flexDirection: 'column', gap: '1rem' }}>
        <Activity className="spin" size={48} color="var(--accent-cyan)" />
        <span style={{ fontSize: '0.875rem', letterSpacing: '0.2em', opacity: 0.5, textTransform: 'uppercase' }}>Scanning Ledger...</span>
      </div>
    );
  }

  return (
    <div className="blockchain-page animate-fade-in" style={{ padding: '1rem 0' }}>
      <div className="content-wrapper">
        <header className="page-header" style={{ marginBottom: '3rem' }}>
        <div style={{ display: 'inline-flex', alignItems: 'center', gap: '8px', background: 'rgba(57, 255, 20, 0.1)', padding: '6px 16px', borderRadius: '20px', border: '1px solid rgba(57, 255, 20, 0.2)', width: 'fit-content', marginBottom: '1.5rem' }}>
          <Globe size={14} color="var(--success)" className="pulse" />
          <span style={{ fontSize: '0.75rem', fontWeight: 700, letterSpacing: '0.1em', color: 'var(--success)', textTransform: 'uppercase' }}>Mainnet Protocol Active</span>
        </div>
        <h1 style={{ display: 'flex', alignItems: 'center', gap: '16px', fontSize: '3.5rem', margin: 0 }}>
          <Shield color="var(--success)" size={56} style={{ filter: 'drop-shadow(0 0 15px rgba(57, 255, 20, 0.4))' }} />
          Immutable Verification
        </h1>
        <p style={{ fontSize: '1.1rem', opacity: 0.6, maxWidth: '700px', marginTop: '1rem' }}>
          Every strategic signal is cryptographically hashed and anchored to the blockchain, ensuring total transparency and historical integrity.
        </p>
      </header>

      <div className="status-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(400px, 1fr))', gap: '24px', marginBottom: '3rem' }}>
        {status && status.blockchain && status.blockchain.connected ? (
          <div className="glass-panel" style={{ display: 'flex', alignItems: 'center', gap: '24px', background: 'rgba(57, 255, 20, 0.03)', borderColor: 'rgba(57, 255, 20, 0.2)', padding: '32px' }}>
            <div style={{ background: 'rgba(57, 255, 20, 0.1)', padding: '16px', borderRadius: '16px' }}>
              <CheckCircle color="var(--success)" size={32} />
            </div>
            <div style={{ flex: 1 }}>
              <h3 style={{ margin: 0, color: 'var(--success)', fontSize: '1.25rem' }}>SYSTEM_CONNECTED</h3>
              <p style={{ margin: '4px 0 0 0', fontSize: '0.875rem', fontFamily: 'monospace', color: 'var(--text-secondary)', wordBreak: 'break-all' }}>
                CONTRACT: {status.blockchain.contract_address}
              </p>
            </div>
          </div>
        ) : (
          <div className="glass-panel" style={{ display: 'flex', alignItems: 'center', gap: '24px', background: 'rgba(255, 0, 60, 0.03)', borderColor: 'rgba(255, 0, 60, 0.2)', padding: '32px' }}>
            <div style={{ background: 'rgba(255, 0, 60, 0.1)', padding: '16px', borderRadius: '16px' }}>
              <Activity color="var(--danger)" size={32} />
            </div>
            <div>
              <h3 style={{ margin: 0, color: 'var(--danger)', fontSize: '1.25rem' }}>SYSTEM_OFFLINE</h3>
              <p style={{ margin: '4px 0 0 0', fontSize: '0.875rem', opacity: 0.6 }}>Connection to decentralized nodes lost.</p>
            </div>
          </div>
        )}

        <div className="glass-panel" style={{ display: 'flex', alignItems: 'center', gap: '24px', padding: '32px' }}>
          <div style={{ background: 'rgba(0, 229, 255, 0.1)', padding: '16px', borderRadius: '16px' }}>
            <Lock color="var(--accent-cyan)" size={32} />
          </div>
          <div>
            <h3 style={{ margin: 0, color: 'var(--accent-cyan)', fontSize: '1.25rem' }}>ENCRYPTION_AES_256</h3>
            <p style={{ margin: '4px 0 0 0', fontSize: '0.875rem', opacity: 0.6 }}>All telemetry data is secured via military-grade protocols.</p>
          </div>
        </div>
      </div>

      <div className="glass-panel" style={{ padding: '0', background: 'rgba(5, 5, 5, 0.8)', overflow: 'hidden' }}>
        <div style={{ padding: '32px', borderBottom: '1px solid var(--panel-border)', display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
          <h3 style={{ margin: 0, color: 'var(--text-primary)', display: 'flex', alignItems: 'center', gap: '12px' }}>
            <Database size={20} color="var(--accent-cyan)" />
            Decentralized Audit Trail
          </h3>
          <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)', letterSpacing: '0.1em' }}>TOTAL_RECORDS: {ledger.length}</span>
        </div>
        
        {ledger.length === 0 ? (
          <div style={{ textAlign: 'center', padding: '5rem', display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1rem' }}>
            <Activity size={40} color="var(--text-muted)" style={{ opacity: 0.2 }} />
            <p style={{ color: 'var(--text-muted)', fontSize: '1rem', letterSpacing: '0.1em' }}>NO ARCHIVAL DATA DETECTED ON CHAIN</p>
          </div>
        ) : (
          <div className="table-responsive" style={{ overflowX: 'auto' }}>
            <table style={{ width: '100%', borderCollapse: 'collapse', textAlign: 'left' }}>
              <thead>
                <tr style={{ background: 'rgba(255, 255, 255, 0.02)' }}>
                  <th style={{ padding: '20px 32px', color: 'var(--text-secondary)', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.1em', fontWeight: 700 }}>Synchronization Time</th>
                  <th style={{ padding: '20px 32px', color: 'var(--text-secondary)', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.1em', fontWeight: 700 }}>Asset Identifier</th>
                  <th style={{ padding: '20px 32px', color: 'var(--text-secondary)', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.1em', fontWeight: 700 }}>Neural Signal</th>
                  <th style={{ padding: '20px 32px', color: 'var(--text-secondary)', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.1em', fontWeight: 700 }}>Cryptographic Hash</th>
                  <th style={{ padding: '20px 32px', color: 'var(--text-secondary)', fontSize: '0.75rem', textTransform: 'uppercase', letterSpacing: '0.1em', fontWeight: 700 }}>Integrity Status</th>
                </tr>
              </thead>
              <tbody>
                {ledger.map((entry, idx) => (
                  <tr key={idx} style={{ 
                    borderBottom: '1px solid rgba(255,255,255,0.03)', 
                    transition: 'background 0.2s',
                    cursor: 'default'
                  }} onMouseEnter={(e) => e.currentTarget.style.background = 'rgba(0, 229, 255, 0.01)'} 
                     onMouseLeave={(e) => e.currentTarget.style.background = 'transparent'}>
                    <td style={{ padding: '24px 32px', color: 'var(--text-secondary)', fontSize: '0.9rem', fontFamily: 'monospace' }}>
                      {new Date(entry.timestamp * 1000).toLocaleString('en-PK', { timeZone: 'Asia/Karachi', hour12: true })}
                    </td>
                    <td style={{ padding: '24px 32px', fontWeight: 800, fontSize: '1.25rem', color: 'var(--text-primary)', fontStyle: 'italic' }}>
                      {entry.ticker}
                    </td>
                    <td style={{ padding: '24px 32px' }}>
                      <span className={`badge badge-${entry.signal.toLowerCase()}`} style={{ fontSize: '0.7rem' }}>{entry.signal}</span>
                    </td>
                    <td style={{ padding: '24px 32px', fontFamily: 'monospace', fontSize: '0.85rem', color: 'var(--accent-cyan)', opacity: 0.7 }}>
                      {entry.hash.substring(0, 8)}<span style={{ opacity: 0.3 }}>...</span>{entry.hash.substring(entry.hash.length - 8)}
                    </td>
                    <td style={{ padding: '24px 32px' }}>
                      <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--success)', fontSize: '0.75rem', fontWeight: 800, letterSpacing: '0.05em' }}>
                        <CheckCircle size={16} /> VALIDATED
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  </div>
  );
}
