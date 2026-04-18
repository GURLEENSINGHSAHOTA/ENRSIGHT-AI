import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { Activity, BrainCircuit, History, Zap } from 'lucide-react';
import Dashboard from './components/Dashboard';
import DecisionPanel from './components/DecisionPanel';
import MemoryPanel from './components/MemoryPanel';
import './index.css';

const API_URL = 'http://localhost:8000';

function App() {
  const [usageData, setUsageData] = useState([]);
  const [recommendation, setRecommendation] = useState(null);
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchData = async () => {
    try {
      setLoading(true);
      setError(null);
      
      const [usageRes, recRes, histRes] = await Promise.all([
        axios.get(`${API_URL}/usage-data`),
        axios.get(`${API_URL}/get-recommendation`).catch(e => ({ data: null })),
        axios.get(`${API_URL}/history`)
      ]);
      
      setUsageData(usageRes.data);
      setRecommendation(recRes.data);
      setHistory(histRes.data);
    } catch (err) {
      console.error("Error fetching data:", err);
      setError("Failed to connect to backend. Please ensure the FastAPI server is running and data is simulated.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchData();
    // Auto refresh every 30 seconds
    const interval = setInterval(fetchData, 30000);
    return () => clearInterval(interval);
  }, []);

  const handleOutcomeSubmit = async (actualSavings) => {
    if (!recommendation) return;
    
    try {
      await axios.post(`${API_URL}/submit-outcome`, {
        action_taken: recommendation.recommended_action,
        actual_savings: parseFloat(actualSavings),
        context: recommendation.context,
        predicted_savings: recommendation.expected_savings
      });
      
      // Refresh data after submission
      await fetchData();
    } catch (err) {
      console.error("Error submitting outcome:", err);
      alert("Failed to submit outcome.");
    }
  };

  return (
    <div className="app-container">
      <header className="header">
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.75rem' }}>
          <div style={{ background: 'linear-gradient(135deg, #3b82f6, #8b5cf6)', padding: '0.5rem', borderRadius: '8px' }}>
            <Zap size={24} color="white" />
          </div>
          <div>
            <h1 style={{ margin: 0, fontSize: '1.5rem' }}>EnerSight AI</h1>
            <p style={{ margin: 0, fontSize: '0.875rem' }}>Hindsight-powered Energy Optimization</p>
          </div>
        </div>
        <div>
          <button className="btn btn-outline" onClick={fetchData} disabled={loading}>
            <Activity size={18} />
            {loading ? 'Syncing...' : 'Refresh Data'}
          </button>
        </div>
      </header>

      {error ? (
        <div className="glass-panel" style={{ padding: '2rem', textAlign: 'center', borderColor: 'var(--danger)' }}>
          <p style={{ color: 'var(--danger)', fontSize: '1.1rem' }}>{error}</p>
          <p>Did you run the backend server and simulate data?</p>
        </div>
      ) : (
        <main className="grid-layout">
          <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
            <Dashboard usageData={usageData} />
            <MemoryPanel history={history} />
          </div>
          <div>
            <DecisionPanel 
              recommendation={recommendation} 
              onSubmitOutcome={handleOutcomeSubmit}
            />
          </div>
        </main>
      )}
    </div>
  );
}

export default App;
