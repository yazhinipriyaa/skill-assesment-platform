import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../AuthContext';
import api from '../api';

export default function Dashboard() {
  const { user } = useAuth();
  const [history, setHistory] = useState([]);
  const navigate = useNavigate();

  useEffect(() => { api.get('/assessment/history').then(r => setHistory(r.data)); }, []);

  const avg = history.length ? (history.reduce((s, h) => s + h.score, 0) / history.length).toFixed(1) : 0;
  const best = history.length ? Math.max(...history.map(h => h.score)) : 0;

  return (
    <div className="page-container">
      <h1>Welcome back, {user?.name}! 👋</h1>

      <div className="stats-grid">
        <div className="stat-card"><h3>{history.length}</h3><p>Assessments Taken</p></div>
        <div className="stat-card"><h3>{avg}%</h3><p>Average Score</p></div>
        <div className="stat-card"><h3>{best}%</h3><p>Best Score</p></div>
      </div>

      <div className="dashboard-actions">
        <button onClick={() => navigate('/skills')} className="btn-primary">+ New Assessment</button>
      </div>

      <h2>Assessment History</h2>
      {history.length === 0 ? (
        <div className="empty-state">
          <p>No assessments yet. <span onClick={() => navigate('/skills')} className="link">Take your first one!</span></p>
        </div>
      ) : (
        <div className="history-list">
          {history.map(h => (
            <div key={h.id} className="history-card">
              <div className="history-info">
                <h4>{h.skill}</h4>
                <p>{new Date(h.date).toLocaleDateString()}</p>
              </div>
              <div className="history-score">
                <span className={`score-badge ${h.score >= 60 ? 'pass' : 'fail'}`}>{h.score}%</span>
                <small>{h.correct}/{h.total} correct</small>
              </div>
              <div className="history-feedback"><p>{h.feedback}</p></div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
