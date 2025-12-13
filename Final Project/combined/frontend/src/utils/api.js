import axios from "axios";

const API_BASE_URL =
  process.env.REACT_APP_API_URL || "http://localhost:5000/api";

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

export const fetchAnimals = (filter = "Reset") => {
  return api.get("/animals", { params: { filter } });
};

export const getBreedStats = (filter = "Reset") => {
  return api.get("/animals/stats/breeds", { params: { filter } });
};

export const getNearestAnimals = (latitude, longitude, filter = "Reset", limit = 5) => {
  return api.post("/animals/nearest", {
    latitude,
    longitude,
    filter,
    limit,
  });
};

export default api;
