import React from 'react';
import ReactMarkdown from 'react-markdown';

const ResultDisplay = ({ result }) => {
  if (!result) return null;

  const { emotion, confidence } = result;

  // Choose emoji based on emotion
  const getEmoji = (emotion) => {
    const lower = emotion.toLowerCase();
    if (lower.includes('happy')) return '😊';
    if (lower.includes('sad') || lower.includes('frown')) return '☹️';
    if (lower.includes('angry')) return '😠';
    if (lower.includes('relax')) return '😌';
    if (lower.includes('alert')) return '👀';
    return '🐕';
  };

  return (
    <div className="result-card">
      <div className="result">
        {getEmoji(emotion)} {emotion}
      </div>
      <div className="confidence">
        Confidence: {(confidence * 100).toFixed(1)}%
      </div>

      {result.analysis && (
        <div className="analysis-card">
          <div className="markdown-content">
            <ReactMarkdown>{result.analysis}</ReactMarkdown>
          </div>
        </div>
      )}
    </div>
  );
};

export default ResultDisplay;
