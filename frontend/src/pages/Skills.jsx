import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import api from '../api';

export default function Skills() {
  const [skills, setSkills] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const navigate = useNavigate();

  useEffect(() => {
    api.get('/skills/')
      .then(r => setSkills(r.data))
      .catch(e => setError('Failed to load skills: ' + e.message));
  }, []);

  const startAssessment = async (skillId) => {
    setLoading(true);
    setError('');
    try {
      const res = await api.post('/assessment/start', { skill_id: skillId });
      navigate('/assessment', { state: res.data });
    } catch (e) {
      const msg = e.response?.data?.error || e.message;
      setError(`Failed to start assessment: ${msg}`);
    } finally {
      setLoading(false);
    }
  };

  const categories = [...new Set(skills.map(s => s.category))];

  return (
    <div className="page-container">
      <h1>Choose a Skill to Assess</h1>
      <p className="subtitle">AI will generate personalized questions based on your selected skill</p>
      {error && <div className="error-msg">{error}</div>}
      {loading && <div className="loading-overlay">🤖 Generating AI questions... please wait</div>}
      {skills.length === 0 && !error && <p>Loading skills...</p>}
      {categories.map(cat => (
        <div key={cat} className="category-section">
          <h3>{cat}</h3>
          <div className="skills-grid">
            {skills.filter(s => s.category === cat).map(skill => (
              <div key={skill.id} className="skill-card" onClick={() => !loading && startAssessment(skill.id)}>
                <h4>{skill.name}</h4>
                <p>{skill.description}</p>
                <span className="start-btn">Start Assessment →</span>
              </div>
            ))}
          </div>
        </div>
      ))}
    </div>
  );
}
