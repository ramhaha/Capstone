import { useState, useEffect } from "react";
import { getNearestAnimals } from "../../utils/api";
import "./LocationSearch.css";

const LocationSearch = ({ filter, onAnimalsFound }) => {
  const [address, setAddress] = useState("");
  const [latitude, setLatitude] = useState("");
  const [longitude, setLongitude] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [limit, setLimit] = useState(5);
  const [geocodeLoading, setGeocodeLoading] = useState(false);
  const [suggestions, setSuggestions] = useState([]);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [suggestionLoading, setSuggestionLoading] = useState(false);

  // Fetch address suggestions as user types
  useEffect(() => {
    const timer = setTimeout(() => {
      if (address.trim().length < 3) {
        setSuggestions([]);
        setShowSuggestions(false);
        return;
      }

      fetchSuggestions(address);
    }, 300);

    return () => clearTimeout(timer);
  }, [address]);

  const fetchSuggestions = async (query) => {
    setSuggestionLoading(true);
    try {
      const response = await fetch(
        `https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(
          query
        )}&limit=3&countrycodes=us`
      );

      const data = await response.json();
      setSuggestions(data || []);
      setShowSuggestions(data && data.length > 0);
    } catch (err) {
      console.error("Error fetching suggestions:", err);
      setSuggestions([]);
    } finally {
      setSuggestionLoading(false);
    }
  };

  const selectSuggestion = (suggestion) => {
    setAddress(suggestion.display_name);
    setLatitude(parseFloat(suggestion.lat).toFixed(4));
    setLongitude(parseFloat(suggestion.lon).toFixed(4));
    setSuggestions([]);
    setShowSuggestions(false);
  };

  const geocodeAddress = async () => {
    if (!address.trim()) {
      setError("Please enter an address");
      return;
    }

    setGeocodeLoading(true);
    setError(null);

    try {
      // Using OpenStreetMap's Nominatim API
      const response = await fetch(
        `https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(
          address
        )}&limit=1`
      );

      const data = await response.json();

      if (!data || data.length === 0) {
        setError(
          "Address not found. Please try a different address or use coordinates."
        );
        setGeocodeLoading(false);
        return;
      }

      const result = data[0];
      setLatitude(parseFloat(result.lat).toFixed(4));
      setLongitude(parseFloat(result.lon).toFixed(4));
      setError(null);
    } catch (err) {
      setError(
        "Failed to geocode address. Please try again or use coordinates."
      );
      console.error(err);
    } finally {
      setGeocodeLoading(false);
    }
  };

  const handleSearch = async (e) => {
    e.preventDefault();
    setError(null);

    if (!latitude || !longitude) {
      await geocodeAddress();
      return;
    }

    const lat = parseFloat(latitude);
    const lon = parseFloat(longitude);

    setLoading(true);

    try {
      const response = await getNearestAnimals(lat, lon, filter, limit);
      if (response.data.success) {
        onAnimalsFound(response.data);
      } else {
        setError(response.data.error || "Failed to find nearest animals");
      }
    } catch (err) {
      setError("Error searching for nearest animals");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="location-search-container">
      <h3>🚨 Find Nearest Rescue Animals</h3>
      <div className="filter-indicator">
        Active Filter:{" "}
        <strong>{filter === "Reset" ? "All Animals" : filter}</strong>
      </div>

      <form onSubmit={handleSearch} className="location-form">
        <div className="form-group" style={{ width: "75%" }}>
          <label htmlFor="address">Address</label>
          <div>
            <input
              id="address"
              type="text"
              placeholder="e.g., 123 Main St, Austin, TX 78701"
              value={address}
              onChange={(e) => setAddress(e.target.value)}
              onFocus={() => address.length >= 3 && setShowSuggestions(true)}
              disabled={loading || geocodeLoading}
              className="location-input"
              autoComplete="off"
            />
            {suggestionLoading && (
              <div className="suggestion-loading">Loading...</div>
            )}
          </div>
          {showSuggestions && suggestions.length > 0 && (
            <div className="suggestions-dropdown">
              {suggestions.map((suggestion, index) => (
                <div
                  key={index}
                  className="suggestion-item"
                  onClick={() => selectSuggestion(suggestion)}
                >
                  <div className="suggestion-name">{suggestion.name}</div>
                  <div className="suggestion-address">
                    {suggestion.display_name}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="form-group" style={{ width: "10%" }}>
          <label htmlFor="limit">Results Limit</label>
          <input
            id="limit"
            type="number"
            min="1"
            max="20"
            value={limit}
            onChange={(e) => setLimit(parseInt(e.target.value) || 5)}
            disabled={loading || geocodeLoading}
            className="location-input"
          />
        </div>
        <button
          style={{ width: "15%" }}
          type="submit"
          disabled={loading || geocodeLoading}
          className="search-button"
        >
          {loading || geocodeLoading ? "Searching..." : "Find Nearest Animals"}
        </button>

        {error && <div className="error-message">{error}</div>}
      </form>
    </div>
  );
};

export default LocationSearch;
