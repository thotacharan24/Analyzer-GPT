import React, { useState } from 'react';
import { analyze } from '../services/api';

interface ChatBoxProps {
  onAnalysis: (result: any) => void;
  onQuestionChange: (question: string) => void;
}

const ChatBox: React.FC<ChatBoxProps> = ({ onAnalysis, onQuestionChange }) => {
  const [question, setQuestion] = useState('');

  const handleAnalyze = async () => {
    if (question) {
      try {
        const result = await analyze(question);
        onAnalysis(result);
      } catch (error) {
        alert('Analysis failed');
      }
    }
  };

  const handleQuestionChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setQuestion(e.target.value);
    onQuestionChange(e.target.value);
  };

  return (
    <div className="chat-section">
      <textarea
        value={question}
        onChange={handleQuestionChange}
        placeholder="Ask a question about the data..."
      />
      <button onClick={handleAnalyze}>Analyze</button>
    </div>
  );
};

export default ChatBox;