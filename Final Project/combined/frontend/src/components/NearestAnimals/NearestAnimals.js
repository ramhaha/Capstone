import "./NearestAnimals.css";

const NearestAnimals = ({ data, filter }) => {
  if (!data || !data.data || data.data.length === 0) {
    return null;
  }

  const { incident_location, data: animals } = data;
  console.log(animals)

  const getFilterLabel = () => {
    switch(filter) {
      case "Water":
        return "Water Rescue";
      case "Mountain":
        return "Mountain or Wilderness Rescue";
      case "Disaster":
        return "Disaster or Individual Tracking";
      default:
        return "All Animals";
    }
  };

  return (
    <div className="nearest-animals-container">
      <div className="location-info">
        <h3>📍 Nearest Rescue Animals</h3>
        <p className="incident-coords">
          Incident Location: {incident_location.latitude.toFixed(4)}°N,{" "}
          {incident_location.longitude.toFixed(4)}°W
        </p>
        <p className="filter-used">
          Filter: <strong>{getFilterLabel()}</strong>
        </p>
      </div>

      <div className="animals-grid">
        {animals.map((animal, index) => (
          <div key={index} className="animal-card">
            <div className="distance-badge">
              {animal.distance_km} km
            </div>

            <div className="animal-header">
              <h4>{animal.name}</h4>
              <span className="rank">#{index + 1}</span>
            </div>

            <div className="animal-details">
              <p>
                <strong>Breed:</strong> {animal.breed}
              </p>
              <p>
                <strong>Type:</strong> {animal.animal_type}
              </p>
              <p>
                <strong>Sex:</strong> {animal.sex_upon_outcome}
              </p>
              <p>
                <strong>Age:</strong> {animal.age_upon_outcome_in_weeks} weeks
              </p>
              <p>
                <strong>Color:</strong> {animal.color}
              </p>
              <p className="coordinates">
                📍 {parseFloat(animal.location_lat).toFixed(4)}°N, {parseFloat(animal.location_long).toFixed(4)}°W
              </p>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default NearestAnimals;
