import { useState, useEffect } from "react";
import { fetchAnimals } from "../../utils/api";
import "./DataTable.css";

const DataTable = ({ filter }) => {
  const [animals, setAnimals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [filterText, setFilterText] = useState("");

  useEffect(() => {
    const response = fetchAnimals(filter);

    response
      .then((response) => {
        setAnimals(response.data.data || []);
      })
      .catch((err) => {
        setError("Failed to load animals");
        console.error(err);
      });

    setLoading(false);
  }, [filter]);

  const filteredAnimals = animals.filter((animal) =>
    Object.values(animal).some(
      (value) =>
        value &&
        value.toString().toLowerCase().includes(filterText.toLowerCase())
    )
  );

  if (loading) return <div className="loading">Loading...</div>;
  if (error) return <div className="error">{error}</div>;

  const columns = animals.length > 0 ? Object.keys(animals[0]) : [];

  return (
    <div className="data-table-container">
      <div className="filter-bar">
        <input
          type="text"
          placeholder="Filter table..."
          value={filterText}
          onChange={(e) => setFilterText(e.target.value)}
          className="filter-input"
        />
      </div>

      <div className="table-wrapper">
        <table className="data-table">
          <thead>
            <tr>
              {columns.map((col) => (
                <th key={col}>{col}</th>
              ))}
            </tr>
          </thead>
          <tbody>
            {filteredAnimals.map((animal, index) => (
              <tr key={index}>
                {columns.map((col) => (
                  <td key={`${index}-${col}`}>{animal[col]}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="table-info">
        Showing {filteredAnimals.length} of {animals.length} records
      </div>
    </div>
  );
};

export default DataTable;
