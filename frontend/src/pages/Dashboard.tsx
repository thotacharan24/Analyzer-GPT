import React, { useState } from 'react';
import FileUpload from '../components/FileUpload';
import ChatBox from '../components/ChatBox';
import ChartView from '../components/ChartView';
import { analyze } from '../services/api';

const Dashboard: React.FC = () => {
  const [metadata, setMetadata] = useState<any>(null);
  const [analysisResult, setAnalysisResult] = useState<any>(null);
  const [chartImage, setChartImage] = useState<string | null>(null);
  const [question, setQuestion] = useState('');

  const handleUpload = (meta: any) => {
    setMetadata(meta);
  };

  const handleAnalysis = (result: any) => {
    setAnalysisResult(result);
    setChartImage(result.chart_image ?? null);
  };

  const handleAnalyze = async () => {
    if (question) {
      try {
        const result = await analyze(question);
        setAnalysisResult(result);
        setChartImage(result.chart_image ?? null);
      } catch (error) {
        alert('Analysis failed');
      }
    }
  };

  return (
    <div>
      <h1>Analyzer GPT</h1>
      <FileUpload onUpload={handleUpload} />
      {metadata && (
        <div className="results">
          <h2>Data Metadata</h2>
          <p>Columns: {metadata.columns.join(', ')}</p>
          <p>Rows: {metadata.rows}</p>
          {metadata.missing && (
            <p>Missing values: {Object.entries(metadata.missing).map(([key, value]) => `${key}: ${value}`).join(', ')}</p>
          )}
        </div>
      )}
      <ChatBox onAnalysis={handleAnalysis} onQuestionChange={setQuestion} />
      <button onClick={handleAnalyze}>Analyze and Create Chart</button>
      {analysisResult && (
        <div className="results">
          <h2>Analysis Results</h2>
          <div>
            <h3>Insights</h3>
            <p>{analysisResult.insights}</p>
          </div>
          <div>
            <h3>Critic</h3>
            <p>{analysisResult.critic}</p>
          </div>
          <div>
            <h3>Strategy</h3>
            <p>{analysisResult.strategy}</p>
          </div>
          {analysisResult.simulation && (
            <div>
              <h3>What-if simulation</h3>
              <p>{analysisResult.simulation}</p>
            </div>
          )}
        </div>
      )}
      <ChartView chartImage={chartImage} />
    </div>
  );
};

export default Dashboard;