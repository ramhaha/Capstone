import { useState } from "react";
import FilterPanel from "./components/FilterPanel/FilterPanel";
import DataTable from "./components/DataTable/DataTable";
import BreedChart from "./components/BreedChart/BreedChart";
import LocationSearch from "./components/LocationSearch/LocationSearch";
import NearestAnimals from "./components/NearestAnimals/NearestAnimals";
import "./App.css";

function App() {
  const [filter, setFilter] = useState("Reset");
  const [tableData, setTableData] = useState([]);
  const [nearestAnimalsData, setNearestAnimalsData] = useState(null);

  const handleFilterChange = (newFilter) => {
    setFilter(newFilter);
    setNearestAnimalsData(null);
  };

  const handleAnimalsFound = (data) => {
    setNearestAnimalsData(data);
  };

  return (
    <div className="app">
      <main className="app-main">
        <FilterPanel onFilterChange={handleFilterChange} />
        
        <LocationSearch 
          filter={filter} 
          onAnimalsFound={handleAnimalsFound} 
        />
        
        {nearestAnimalsData && (
          <NearestAnimals data={nearestAnimalsData} filter={filter} />
        )}
        
        <DataTable filter={filter} />

        <hr />

        <BreedChart data={tableData} filter={filter} />
      </main>
    </div>
  );
}

export default App;
