import React, { useState } from 'react';
import ImageUpload from './components/ImageUpload';
import ResultDisplay from './components/ResultDisplay';
import { predictEmotion } from './api';
import './index.css';

function App() {
    const [file, setFile] = useState(null);
    const [result, setResult] = useState(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState(null);

    const handleImageSelect = (selectedFile) => {
        setFile(selectedFile);
        setResult(null);
        setError(null);
    };

    const handlePredict = async () => {
        if (!file) return;

        setLoading(true);
        setError(null);

        try {
            const data = await predictEmotion(file);
            setResult(data);
        } catch (err) {
            setError("Failed to classify image. Please ensure the backend is running.");
            console.error(err);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="container">
            <h1>Dog Emotion Classification 🐾</h1>

            <div className="card">
                <ImageUpload onImageSelect={handleImageSelect} />

                {file && (
                    <div style={{ marginTop: '1rem' }}>
                        <button onClick={handlePredict} disabled={loading}>
                            {loading ? 'Analyzing...' : 'Identify Emotion'}
                        </button>
                    </div>
                )}

                {loading && <div className="loader"></div>}

                {error && <p style={{ color: 'red' }}>{error}</p>}

                <ResultDisplay result={result} />
            </div>

            <footer className="credits">
                Developed by Wickramarathna H P G K M (IT21234866)
            </footer>
        </div>
    );
}

export default App;
