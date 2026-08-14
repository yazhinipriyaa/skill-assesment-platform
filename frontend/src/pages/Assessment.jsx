import { useState, useEffect } from 'react';
import { useLocation, useNavigate } from 'react-router-dom';
import api from '../api';

export default function Assessment() {
  const { state } = useLocation();
  const navigate = useNavigate();
  const [current, setCurrent] = useState(0);
  const [answers, setAnswers] = useState({});
  const [timeLeft, setTimeLeft] = useState(600); // 10 minutes

  useEffect(() => {
    const timer = setInterval(() => {
      setTimeLeft(t => { if (t <= 1) { clearInterval(timer); handleSubmit(); return 0; } return t - 1; });
    }, 1000);
    return () => clearInterval(timer);
  }, []);

  if (!state) { navigate('/skills'); return null; }

  const { assessment_id, skill, questions } = state;
  const question = questions[current];
  const mins = String(Math.floor(timeLeft / 60)).padStart(2, '0');
  const secs = String(timeLeft % 60).padStart(2, '0');

  const handleAnswer = (option) => {
    setAnswers({ ...answers, [question.id]: option[0] }); // store "A", "B", etc.
  };

  const handleSubmit = async () => {
    const answerList = Object.entries(answers).map(([qid, ans]) => ({ question_id: parseInt(qid), answer: ans }));
    try {
      const res = await api.post('/assessment/submit', { assessment_id, answers: answerList });
      navigate('/result', { state: { ...res.data, skill } });
    } catch {
      alert('Submission failed. Try again.');
    }
  };

  return (
    <div className="assessment-container">
      <div className="assessment-header">
        <span className="skill-badge">{skill}</span>
        <span className="timer">⏱ {mins}:{secs}</span>
        <span>{current + 1} / {questions.length}</span>
      </div>

      <div className="progress-bar">
        <div style={{ width: `${((current + 1) / questions.length) * 100}%` }} />
      </div>

      <div className="question-card">
        <span className={`difficulty-badge ${question.difficulty}`}>{question.difficulty}</span>
        <h3>{question.question}</h3>
        <div className="options-grid">
          {question.options.map((opt, i) => (
            <button key={i}
              className={`option-btn ${answers[question.id] === opt[0] ? 'selected' : ''}`}
              onClick={() => handleAnswer(opt)}>
              {opt}
            </button>
          ))}
        </div>
      </div>

      <div className="assessment-nav">
        <button onClick={() => setCurrent(c => c - 1)} disabled={current === 0} className="btn-secondary">← Previous</button>
        {current < questions.length - 1
          ? <button onClick={() => setCurrent(c => c + 1)} className="btn-primary">Next →</button>
          : <button onClick={handleSubmit} className="btn-submit">Submit Assessment</button>
        }
      </div>
    </div>
  );
}
