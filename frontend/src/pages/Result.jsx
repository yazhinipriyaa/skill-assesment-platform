import { useLocation, useNavigate } from 'react-router-dom';

export default function Result() {
  const { state } = useLocation();
  const navigate = useNavigate();

  if (!state) { navigate('/skills'); return null; }

  const { score, correct, total, feedback, skill } = state;
  const level = score >= 80 ? 'Expert' : score >= 60 ? 'Intermediate' : score >= 40 ? 'Beginner' : 'Needs Practice';
  const color = score >= 80 ? '#22c55e' : score >= 60 ? '#3b82f6' : score >= 40 ? '#f59e0b' : '#ef4444';

  return (
    <div className="result-container">
      <div className="result-card">
        <h2>Assessment Complete! 🎉</h2>
        <p className="result-skill">{skill}</p>

        <div className="score-circle" style={{ borderColor: color }}>
          <span style={{ color }}>{score}%</span>
          <small>{level}</small>
        </div>

        <div className="score-stats">
          <div><strong>{correct}</strong><span>Correct</span></div>
          <div><strong>{total - correct}</strong><span>Wrong</span></div>
          <div><strong>{total}</strong><span>Total</span></div>
        </div>

        <div className="ai-feedback">
          <h4>🤖 AI Feedback</h4>
          <p>{feedback}</p>
        </div>

        <div className="result-actions">
          <button onClick={() => navigate('/skills')} className="btn-primary">Try Another Skill</button>
          <button onClick={() => navigate('/dashboard')} className="btn-secondary">View Dashboard</button>
        </div>
      </div>
    </div>
  );
}
