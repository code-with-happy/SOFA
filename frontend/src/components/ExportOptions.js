import React from 'react';
import { ArrowDownTrayIcon } from '@heroicons/react/24/outline';

const ExportOptions = ({ events, filename }) => {
  const handleExportCSV = () => {
    if (!events || events.length === 0) return;
    
    // Convert events to CSV format
    const headers = ['Event Type', 'Description', 'Start Time', 'End Time', 'Confidence', 'Needs Review'];
    const csvRows = [
      headers.join(','),
      ...events.map(event => [
        `"${event.event_type}"`,
        `"${event.description.replace(/"/g, '""')}"`,
        event.start_time ? `"${event.start_time}"` : '',
        event.end_time ? `"${event.end_time}"` : '',
        event.confidence,
        event.needs_review ? 'Yes' : 'No'
      ].join(','))
    ];
    
    const csvContent = csvRows.join('\n');
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    
    // Create download link and trigger download
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `${filename || 'events'}_export.csv`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };
  
  const handleExportJSON = () => {
    if (!events || events.length === 0) return;
    
    // Convert events to JSON format
    const jsonContent = JSON.stringify(events, null, 2);
    const blob = new Blob([jsonContent], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    
    // Create download link and trigger download
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', `${filename || 'events'}_export.json`);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
  };
  
  return (
    <div className="flex space-x-2">
      <button
        onClick={handleExportCSV}
        disabled={!events || events.length === 0}
        className={`inline-flex items-center px-3 py-2 border border-transparent text-sm leading-4 font-medium rounded-md shadow-sm ${!events || events.length === 0 ? 'bg-gray-300 text-gray-500 cursor-not-allowed' : 'text-white bg-primary-600 hover:bg-primary-700'}`}
      >
        <ArrowDownTrayIcon className="-ml-0.5 mr-2 h-4 w-4" />
        Export CSV
      </button>
      <button
        onClick={handleExportJSON}
        disabled={!events || events.length === 0}
        className={`inline-flex items-center px-3 py-2 border border-transparent text-sm leading-4 font-medium rounded-md shadow-sm ${!events || events.length === 0 ? 'bg-gray-300 text-gray-500 cursor-not-allowed' : 'text-white bg-primary-600 hover:bg-primary-700'}`}
      >
        <ArrowDownTrayIcon className="-ml-0.5 mr-2 h-4 w-4" />
        Export JSON
      </button>
    </div>
  );
};

export default ExportOptions;