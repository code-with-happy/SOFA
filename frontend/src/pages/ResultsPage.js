import React from 'react';
import { useNavigate } from 'react-router-dom';
import EventTable from '../components/EventTable';
import ExportOptions from '../components/ExportOptions';

const ResultsPage = ({ extractionResults }) => {
  const navigate = useNavigate();
  
  // If no results, redirect to upload page
  if (!extractionResults) {
    React.useEffect(() => {
      navigate('/');
    }, [navigate]);
    return null;
  }
  
  const { filename, events, processed_at, event_count, error } = extractionResults;
  
  // Handle batch processing results
  const isBatch = Array.isArray(extractionResults);
  const totalEvents = isBatch 
    ? extractionResults.reduce((sum, result) => sum + result.event_count, 0)
    : event_count;
  
  const allEvents = isBatch
    ? extractionResults.flatMap(result => result.events.map(event => ({
        ...event,
        source_file: result.filename
      })))
    : events;
  
  const handleNewUpload = () => {
    navigate('/');
  };
  
  return (
    <div className="max-w-6xl mx-auto">
      <div className="flex justify-between items-center mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Extraction Results</h1>
          <p className="mt-1 text-sm text-gray-500">
            {isBatch 
              ? `${extractionResults.length} files processed with ${totalEvents} events extracted`
              : `${totalEvents} events extracted from ${filename}`}
          </p>
        </div>
        <div className="flex space-x-4">
          <ExportOptions 
            events={allEvents} 
            filename={isBatch ? 'batch_results' : filename.split('.')[0]}
          />
          <button
            onClick={handleNewUpload}
            className="inline-flex items-center px-3 py-2 border border-gray-300 shadow-sm text-sm leading-4 font-medium rounded-md text-gray-700 bg-white hover:bg-gray-50"
          >
            New Upload
          </button>
        </div>
      </div>
      
      {error ? (
        <div className="bg-red-50 border-l-4 border-red-400 p-4 mb-6">
          <div className="flex">
            <div className="flex-shrink-0">
              <svg className="h-5 w-5 text-red-400" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor" aria-hidden="true">
                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
              </svg>
            </div>
            <div className="ml-3">
              <p className="text-sm text-red-700">
                {error}
              </p>
            </div>
          </div>
        </div>
      ) : null}
      
      {isBatch ? (
        <div className="space-y-8">
          {/* Combined results table */}
          <div className="bg-white shadow-md rounded-lg overflow-hidden">
            <div className="px-6 py-4 border-b border-gray-200">
              <h2 className="text-lg font-medium text-gray-900">All Extracted Events</h2>
            </div>
            <EventTable events={allEvents} />
          </div>
          
          {/* Individual file results */}
          {extractionResults.map((result, index) => (
            <div key={index} className="bg-white shadow-md rounded-lg overflow-hidden">
              <div className="px-6 py-4 border-b border-gray-200">
                <h2 className="text-lg font-medium text-gray-900">{result.filename}</h2>
                <p className="text-sm text-gray-500">
                  {result.event_count} events extracted • Processed at {new Date(result.processed_at).toLocaleString()}
                </p>
              </div>
              <EventTable events={result.events} />
            </div>
          ))}
        </div>
      ) : (
        <div className="bg-white shadow-md rounded-lg overflow-hidden">
          <div className="px-6 py-4 border-b border-gray-200">
            <h2 className="text-lg font-medium text-gray-900">{filename}</h2>
            <p className="text-sm text-gray-500">
              Processed at {new Date(processed_at).toLocaleString()}
            </p>
          </div>
          <EventTable events={events} />
        </div>
      )}
      
      <div className="mt-6 bg-yellow-50 border-l-4 border-yellow-400 p-4">
        <div className="flex">
          <div className="flex-shrink-0">
            <svg className="h-5 w-5 text-yellow-400" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor" aria-hidden="true">
              <path fillRule="evenodd" d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z" clipRule="evenodd" />
            </svg>
          </div>
          <div className="ml-3">
            <p className="text-sm text-yellow-700">
              <strong>Note:</strong> Events marked as "Needs Review" may have incomplete information or low confidence scores. Please verify these events manually.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default ResultsPage;