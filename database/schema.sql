CREATE DATABASE IF NOT EXISTS skill_assessment;
USE skill_assessment;

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE skills (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(100),
    description TEXT
);

CREATE TABLE assessments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    skill_id INT NOT NULL,
    score FLOAT,
    total_questions INT,
    correct_answers INT,
    ai_feedback TEXT,
    status ENUM('in_progress', 'completed') DEFAULT 'in_progress',
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP NULL,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (skill_id) REFERENCES skills(id)
);

CREATE TABLE questions (
    id INT AUTO_INCREMENT PRIMARY KEY,
    assessment_id INT NOT NULL,
    question_text TEXT NOT NULL,
    options JSON,
    correct_answer VARCHAR(255),
    user_answer VARCHAR(255),
    is_correct BOOLEAN,
    difficulty ENUM('easy', 'medium', 'hard') DEFAULT 'medium',
    FOREIGN KEY (assessment_id) REFERENCES assessments(id)
);

INSERT INTO skills (name, category, description) VALUES
('Python', 'Programming', 'Python programming language fundamentals and advanced concepts'),
('JavaScript', 'Programming', 'JavaScript ES6+ and web development'),
('React', 'Frontend', 'React.js library for building user interfaces'),
('SQL', 'Database', 'Structured Query Language for databases'),
('Machine Learning', 'AI/ML', 'Machine learning algorithms and concepts'),
('Data Structures', 'Computer Science', 'Arrays, trees, graphs, and algorithms'),
('HTML/CSS', 'Frontend', 'Web markup and styling'),
('Node.js', 'Backend', 'Server-side JavaScript with Node.js');
