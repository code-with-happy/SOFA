import React, { useMemo } from 'react';
import { useTable, useSortBy, useFilters, useGlobalFilter } from 'react-table';
import { ExclamationCircleIcon } from '@heroicons/react/24/outline';

const EventTable = ({ events }) => {
  const data = useMemo(() => events || [], [events]);
  
  const columns = useMemo(() => [
    {
      Header: 'Event Type',
      accessor: 'event_type',
      Cell: ({ value }) => (
        <span className="capitalize">{value.replace('_', ' ')}</span>
      ),
      Filter: SelectColumnFilter,
    },
    {
      Header: 'Description',
      accessor: 'description',
      disableFilters: true,
      Cell: ({ value }) => (
        <div className="truncate max-w-xs" title={value}>
          {value}
        </div>
      ),
    },
    {
      Header: 'Start Time',
      accessor: 'start_time',
      Cell: ({ value }) => (
        value ? new Date(value).toLocaleString() : 'N/A'
      ),
      disableFilters: true,
    },
    {
      Header: 'End Time',
      accessor: 'end_time',
      Cell: ({ value }) => (
        value ? new Date(value).toLocaleString() : 'N/A'
      ),
      disableFilters: true,
    },
    {
      Header: 'Confidence',
      accessor: 'confidence',
      Cell: ({ value }) => {
        // Determine color based on confidence level
        let colorClass = 'bg-red-100 text-red-800';
        if (value >= 0.9) {
          colorClass = 'bg-green-100 text-green-800';
        } else if (value >= 0.7) {
          colorClass = 'bg-yellow-100 text-yellow-800';
        }
        
        return (
          <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${colorClass}`}>
            {Math.round(value * 100)}%
          </span>
        );
      },
      disableFilters: true,
    },
    {
      Header: 'Needs Review',
      accessor: 'needs_review',
      Cell: ({ value }) => (
        value ? (
          <div className="flex items-center text-yellow-500">
            <ExclamationCircleIcon className="h-5 w-5 mr-1" />
            <span>Yes</span>
          </div>
        ) : (
          <span className="text-gray-500">No</span>
        )
      ),
      Filter: SelectColumnFilter,
    },
  ], []);
  
  const {
    getTableProps,
    getTableBodyProps,
    headerGroups,
    rows,
    prepareRow,
    state,
    setGlobalFilter,
  } = useTable(
    { columns, data },
    useFilters,
    useGlobalFilter,
    useSortBy
  );
  
  const { globalFilter } = state;
  
  return (
    <div className="mt-4">
      <div className="mb-4 flex justify-between items-center">
        <div>
          <label htmlFor="search" className="sr-only">Search</label>
          <input
            id="search"
            type="text"
            value={globalFilter || ''}
            onChange={e => setGlobalFilter(e.target.value)}
            placeholder="Search events..."
            className="shadow-sm focus:ring-primary-500 focus:border-primary-500 block w-full sm:text-sm border-gray-300 rounded-md"
          />
        </div>
        <div className="text-sm text-gray-500">
          {rows.length} {rows.length === 1 ? 'event' : 'events'} found
        </div>
      </div>
      
      <div className="overflow-x-auto">
        <table {...getTableProps()} className="min-w-full divide-y divide-gray-200">
          <thead className="bg-gray-50">
            {headerGroups.map(headerGroup => (
              <tr {...headerGroup.getHeaderGroupProps()}>
                {headerGroup.headers.map(column => (
                  <th
                    {...column.getHeaderProps(column.getSortByToggleProps())}
                    className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider"
                  >
                    <div className="flex items-center">
                      {column.render('Header')}
                      <span>
                        {column.isSorted
                          ? column.isSortedDesc
                            ? ' 🔽'
                            : ' 🔼'
                          : ''}
                      </span>
                    </div>
                    {!column.disableFilters && column.canFilter ? column.render('Filter') : null}
                  </th>
                ))}
              </tr>
            ))}
          </thead>
          <tbody {...getTableBodyProps()} className="bg-white divide-y divide-gray-200">
            {rows.length > 0 ? (
              rows.map(row => {
                prepareRow(row);
                return (
                  <tr {...row.getRowProps()} className="hover:bg-gray-50">
                    {row.cells.map(cell => (
                      <td
                        {...cell.getCellProps()}
                        className="px-6 py-4 whitespace-nowrap text-sm text-gray-500"
                      >
                        {cell.render('Cell')}
                      </td>
                    ))}
                  </tr>
                );
              })
            ) : (
              <tr>
                <td colSpan={columns.length} className="px-6 py-4 text-center text-sm text-gray-500">
                  No events found
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

// Filter component for select columns
function SelectColumnFilter({
  column: { filterValue, setFilter, preFilteredRows, id },
}) {
  const options = useMemo(() => {
    const options = new Set();
    preFilteredRows.forEach(row => {
      options.add(row.values[id]);
    });
    return [...options.values()];
  }, [id, preFilteredRows]);

  return (
    <select
      value={filterValue}
      onChange={e => setFilter(e.target.value || undefined)}
      className="mt-1 block w-full rounded-md border-gray-300 shadow-sm focus:border-primary-500 focus:ring-primary-500 text-xs"
    >
      <option value="">All</option>
      {options.map((option, i) => (
        <option key={i} value={option}>
          {id === 'needs_review' ? (option ? 'Yes' : 'No') : option}
        </option>
      ))}
    </select>
  );
}

export default EventTable;