import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { ArrowLeft, TrendingUp, TrendingDown, Minus, Shield, Activity, Zap } from 'lucide-react';
import { getStockData, getStockHistory, createPrediction } from '../services/api';

export default function StockDetail() {
  const { ticker } = useParams();
  const [data, setData] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      setLoading(true);
      try {
        const stockRes = await getStockData(ticker);
        const histRes = await getStockHistory(ticker, '1mo');
        
        let predictionData = stockRes.data.latest_prediction;
        if (!predictionData) {
          const predRes = await createPrediction(ticker);
          predictionData = predRes.data.prediction;
        }

        setData({
          stock: stockRes.data.stock,
          prediction: predictionData
        });
        
        if (histRes.data && histRes.data.data) {
          setHistory(histRes.data.data.map(d => ({
            name: d.date.substring(5), // MM-DD
            price: d.close
          })));
        }
      } catch (error) {
        console.error("Error fetching stock data:", error);
      } finally {
        setLoading(false);
      }
    };

    if (ticker) {
      fetchData();
    }
  }, [ticker]);

  if (loading) {
    return (
      <div className="loading-state" style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100%', flexDirection: 'column', gap: '1rem' }}>
        <Activity className="spin" size={48} color="var(--accent-cyan)" />
        <span style={{ fontSize: '0.875rem', letterSpacing: '0.2em', opacity: 0.5, textTransform: 'uppercase' }}>Synchronizing Nodes...</span>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="error-state" style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: '1rem', paddingTop: '5rem' }}>
        <h2>SIGNAL LOST OR TICKER INVALID</h2>
        <Link to="/" className="btn btn-secondary"><ArrowLeft size={16} /> RETURN TO DASHBOARD</Link>
      </div>
    );
  }

  const { stock, prediction } = data;
  
  const getSignalBadge = (signal) => {
    if (!signal) return null;
    const s = signal.toUpperCase();
    if (s === 'BUY') return <span className="badge badge-buy"><TrendingUp size={14} style={{ marginRight: 4 }} /> STRONG BUY</span>;
    if (s === 'SELL') return <span className="badge badge-sell"><TrendingDown size={14} style={{ marginRight: 4 }} /> SELL SIGNAL</span>;
    return <span className="badge badge-neutral"><Minus size={14} style={{ marginRight: 4 }} /> HOLD / NEUTRAL</span>;
  };

  return (
    <div className="stock-detail animate-fade-in" style={{ padding: '1rem 0' }}>
      <div className="content-wrapper">
        <Link to="/" className="back-link" style={{ display: 'inline-flex', alignItems: 'center', gap: '8px', color: 'var(--accent-cyan)', textDecoration: 'none', marginBottom: '2rem', fontSize: '0.875rem', letterSpacing: '0.1em', fontWeight: 600 }}>
          <ArrowLeft size={16} /> DASHBOARD
        </Link>

      <header className="detail-header" style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'space-between', alignItems: 'center', marginBottom: '3rem', gap: '2rem' }}>
        <div>
          <div style={{ display: 'flex', alignItems: 'center', gap: '16px', marginBottom: '8px' }}>
            <h1 style={{ margin: 0, fontSize: '2.5rem', letterSpacing: '-0.05em' }}>{stock.ticker}</h1>
            {prediction && getSignalBadge(prediction.signal)}
          </div>
          <div style={{ fontSize: '2.5rem', fontWeight: 800, color: 'var(--text-primary)' }}>
            {stock.price ? `$${Number(stock.price).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}` : '---'}
          </div>
        </div>
        
        {prediction && (
          <div className="glass-panel" style={{ textAlign: 'right', minWidth: '250px', display: 'flex', flexDirection: 'column', alignItems: 'flex-end', border: '1px solid rgba(0, 229, 255, 0.2)', background: 'rgba(0, 229, 255, 0.02)' }}>
            <h4 style={{ margin: '0 0 4px 0', color: 'var(--text-secondary)', fontSize: '0.875rem', letterSpacing: '0.1em', textTransform: 'uppercase' }}>AI Neural Confidence</h4>
            <div style={{ fontSize: '3.5rem', fontWeight: 800, color: prediction.confidence > 70 ? 'var(--success)' : 'var(--warning)', lineHeight: 1, textShadow: prediction.confidence > 70 ? '0 0 20px rgba(57, 255, 20, 0.4)' : 'none' }}>
              {prediction.confidence}%
            </div>
            <div style={{ fontSize: '0.75rem', display: 'flex', alignItems: 'center', gap: '6px', marginTop: '12px', color: 'var(--accent-cyan)', letterSpacing: '0.1em' }}>
              <Shield size={14} /> IMMUTABLE ON-CHAIN RECORD
            </div>
          </div>
        )}
      </header>

      <div className="chart-container glass-panel" style={{ height: '450px', marginBottom: '3rem', padding: '32px', position: 'relative' }}>
        <div style={{ position: 'absolute', top: '32px', left: '32px', zIndex: 10 }}>
           <h3 style={{ margin: 0 }}>PRICE ACTION (1M)</h3>
           <p style={{ margin: 0, fontSize: '0.875rem', opacity: 0.5, letterSpacing: '0.05em' }}>HISTORICAL DATA AGGREGATION</p>
        </div>
        
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={history} margin={{ top: 60, right: 0, left: -20, bottom: 0 }}>
            <defs>
              <linearGradient id="colorPrice" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#00ffff" stopOpacity={0.5}/>
                <stop offset="95%" stopColor="#00ffff" stopOpacity={0}/>
              </linearGradient>
            </defs>
            <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.05)" vertical={false} />
            <XAxis dataKey="name" stroke="var(--text-secondary)" tick={{ fill: 'var(--text-secondary)', fontSize: 12 }} axisLine={false} tickLine={false} dy={10} />
            <YAxis domain={['auto', 'auto']} stroke="var(--text-secondary)" tick={{ fill: 'var(--text-secondary)', fontSize: 12 }} axisLine={false} tickLine={false} dx={-10} />
            <Tooltip 
              contentStyle={{ backgroundColor: 'rgba(0,0,0,0.8)', borderColor: 'var(--accent-cyan)', borderRadius: '12px', backdropFilter: 'blur(12px)', color: '#fff', boxShadow: '0 0 20px rgba(0, 229, 255, 0.2)' }}
              itemStyle={{ color: 'var(--accent-cyan)', fontWeight: 'bold' }}
              labelStyle={{ color: 'var(--text-secondary)' }}
            />
            <Area type="monotone" dataKey="price" stroke="#00ffff" strokeWidth={4} fillOpacity={0.6} fill="url(#colorPrice)" activeDot={{ r: 8, fill: '#000', stroke: '#00ffff', strokeWidth: 2 }} />
          </AreaChart>
        </ResponsiveContainer>
      </div>
      
      <div className="insights-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(300px, 1fr))', gap: '24px' }}>
        <div className="glass-panel" style={{ borderLeft: '4px solid var(--accent-magenta)' }}>
          <h3 style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <Zap color="var(--accent-magenta)" size={20} />
            Model Ensemble Protocol
          </h3>
          <p style={{ fontSize: '0.875rem' }}>This cryptographic prediction was forged by 4 specialized quantum-grade algorithms.</p>
          <ul style={{ listStyle: 'none', padding: 0, marginTop: '1.5rem', display: 'flex', flexDirection: 'column', gap: '16px' }}>
            <li style={{ display: 'flex', justifyContent: 'space-between', paddingBottom: '16px', borderBottom: '1px solid rgba(255,255,255,0.05)', alignItems: 'center' }}>
              <span style={{ fontSize: '0.875rem', letterSpacing: '0.05em' }}>GLOBAL SENTIMENT</span>
              <span style={{ fontWeight: 800, color: 'var(--success)', fontSize: '0.75rem', background: 'var(--success-bg)', padding: '4px 8px', borderRadius: '4px' }}>SYNCED</span>
            </li>
            <li style={{ display: 'flex', justifyContent: 'space-between', paddingBottom: '16px', borderBottom: '1px solid rgba(255,255,255,0.05)', alignItems: 'center' }}>
              <span style={{ fontSize: '0.875rem', letterSpacing: '0.05em' }}>TECHNICAL INDICATORS</span>
              <span style={{ fontWeight: 800, color: 'var(--success)', fontSize: '0.75rem', background: 'var(--success-bg)', padding: '4px 8px', borderRadius: '4px' }}>SYNCED</span>
            </li>
            <li style={{ display: 'flex', justifyContent: 'space-between', paddingBottom: '16px', borderBottom: '1px solid rgba(255,255,255,0.05)', alignItems: 'center' }}>
              <span style={{ fontSize: '0.875rem', letterSpacing: '0.05em' }}>ORDER BOOK LIQUIDITY</span>
              <span style={{ fontWeight: 800, color: 'var(--success)', fontSize: '0.75rem', background: 'var(--success-bg)', padding: '4px 8px', borderRadius: '4px' }}>SYNCED</span>
            </li>
            <li style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
              <span style={{ fontSize: '0.875rem', letterSpacing: '0.05em' }}>NEWS AGGREGATOR</span>
              <span style={{ fontWeight: 800, color: 'var(--success)', fontSize: '0.75rem', background: 'var(--success-bg)', padding: '4px 8px', borderRadius: '4px' }}>SYNCED</span>
            </li>
          </ul>
        </div>
        </div>
      </div>
    </div>
  );
}
