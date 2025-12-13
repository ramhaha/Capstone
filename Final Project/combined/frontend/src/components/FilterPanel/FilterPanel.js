import { useState } from 'react';
import './FilterPanel.css';

const FilterPanel = ({ onFilterChange }) => {
  const [selectedFilter, setSelectedFilter] = useState('Reset');

  const filters = [
    { value: 'Reset', label: 'Reset' },
    { value: 'Water', label: 'Water Rescue' },
    { value: 'Mountain', label: 'Mountain or Wilderness Rescue' },
    { value: 'Disaster', label: 'Disaster or Individual Tracking' },
  ];

  const handleFilterChange = (value) => {
    setSelectedFilter(value);
    onFilterChange(value);
  };

  return (
    <div className="filter-panel">
      <h3>Rescue Type Filter</h3>
      <div className="filter-options">
        {filters.map((filter) => (
          <label key={filter.value} className="filter-label">
            <input
              type="radio"
              name="filter"
              value={filter.value}
              checked={selectedFilter === filter.value}
              onChange={(e) => handleFilterChange(e.target.value)}
              className="filter-radio"
            />
            <span>{filter.label}</span>
          </label>
        ))}
      </div>
    </div>
  );
};

export default FilterPanel;
