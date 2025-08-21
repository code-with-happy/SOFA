import React from 'react';
import { useNavigate } from 'react-router-dom';
import FileUpload from '../components/FileUpload';

const UploadPage = ({ onExtractionComplete }) => {
  const navigate = useNavigate();
  
  const handleExtractionComplete = (results) => {
    onExtractionComplete(results);
    navigate('/results');
  };
  
  return (
    <div className="max-w-4xl mx-auto">
      <div className="text-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900">SoF Event Extractor</h1>
        <p className="mt-2 text-lg text-gray-600">
          Upload Statement of Facts documents to extract port operation events
        </p>
      </div>
      
      <div className="bg-white shadow-md rounded-lg p-6">
        <FileUpload onExtractionComplete={handleExtractionComplete} />
      </div>
      
      <div className="mt-8 bg-white shadow-md rounded-lg p-6">
        <h2 className="text-xl font-semibold text-gray-800 mb-4">How It Works</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="flex flex-col items-center text-center">
            <div className="bg-primary-100 p-3 rounded-full">
              <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" className="w-8 h-8 text-primary-600">
                <path strokeLinecap="round" strokeLinejoin="round" d="M3 16.5v2.25A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75V16.5m-13.5-9L12 3m0 0l4.5 4.5M12 3v13.5" />
              </svg>
            </div>
            <h3 className="mt-3 text-lg font-medium text-gray-900">1. Upload Documents</h3>
            <p className="mt-1 text-sm text-gray-500">
              Upload PDF or Word documents containing Statement of Facts information
            </p>
          </div>
          
          <div className="flex flex-col items-center text-center">
            <div className="bg-primary-100 p-3 rounded-full">
              <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" className="w-8 h-8 text-primary-600">
                <path strokeLinecap="round" strokeLinejoin="round" d="M9.75 3.104v5.714a2.25 2.25 0 01-.659 1.591L5 14.5M9.75 3.104c-.251.023-.501.05-.75.082m.75-.082a24.301 24.301 0 014.5 0m0 0v5.714c0 .597.237 1.17.659 1.591L19.8 15.3M14.25 3.104c.251.023.501.05.75.082M19.8 15.3l-1.57.393A9.065 9.065 0 0112 15a9.065 9.065 0 00-6.23-.693L5 14.5m14.8.8l1.402 1.402c1.232 1.232.65 3.318-1.067 3.611A48.309 48.309 0 0112 21c-2.773 0-5.491-.235-8.135-.687-1.718-.293-2.3-2.379-1.067-3.61L5 14.5" />
              </svg>
            </div>
            <h3 className="mt-3 text-lg font-medium text-gray-900">2. Automatic Extraction</h3>
            <p className="mt-1 text-sm text-gray-500">
              Our system analyzes the documents and extracts port operation events with timestamps
            </p>
          </div>
          
          <div className="flex flex-col items-center text-center">
            <div className="bg-primary-100 p-3 rounded-full">
              <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" strokeWidth={1.5} stroke="currentColor" className="w-8 h-8 text-primary-600">
                <path strokeLinecap="round" strokeLinejoin="round" d="M3 16.5v2.25A2.25 2.25 0 005.25 21h13.5A2.25 2.25 0 0021 18.75V16.5M16.5 12L12 16.5m0 0L7.5 12m4.5 4.5V3" />
              </svg>
            </div>
            <h3 className="mt-3 text-lg font-medium text-gray-900">3. Review & Export</h3>
            <p className="mt-1 text-sm text-gray-500">
              Review the extracted events, filter results, and export to CSV or JSON format
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default UploadPage;