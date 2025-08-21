import React, { useState } from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Header from './components/Header';
import Footer from './components/Footer';
import UploadPage from './pages/UploadPage';
import ResultsPage from './pages/ResultsPage';
import AboutPage from './pages/AboutPage';

function App() {
  const [extractionResults, setExtractionResults] = useState(null);
  
  const handleExtractionComplete = (results) => {
    setExtractionResults(results);
  };

  return (
    <Router>
      <div className="flex flex-col min-h-screen">
        <Header />
        <main className="flex-grow container mx-auto px-4 py-8">
          <Routes>
            <Route 
              path="/" 
              element={
                <UploadPage 
                  onExtractionComplete={handleExtractionComplete} 
                />
              } 
            />
            <Route 
              path="/results" 
              element={
                <ResultsPage 
                  extractionResults={extractionResults} 
                />
              } 
            />
            <Route path="/about" element={<AboutPage />} />
          </Routes>
        </main>
        <Footer />
      </div>
    </Router>
  );
}

export default App;