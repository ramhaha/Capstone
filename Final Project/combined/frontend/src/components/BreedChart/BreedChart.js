import { useState, useEffect } from "react";
import Plot from "react-plotly.js";
import { getBreedStats } from "../../utils/api";
import "./BreedChart.css";

const BreedChart = ({ data, filter }) => {
  const [chartData, setChartData] = useState([]);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (data && data.length > 0) {
      generateChart(data);
    } else {
      loadChartData();
    }
  }, [data, filter]);

  const loadChartData = async () => {
    setLoading(true);
    try {
      const response = await getBreedStats(filter);
      generateChart(response.data.data || []);
    } catch (error) {
      console.error("Failed to load breed stats:", error);
    }
    setLoading(false);
  };

  const generateChart = (stats) => {
    if (stats.length === 0) {
      setChartData([]);
      return;
    }

    const breeds = stats.map((s) => s._id);
    const counts = stats.map((s) => s.count);

    setChartData([
      {
        values: counts,
        labels: breeds,
        type: "pie",
        marker: {
          line: {
            color: "white",
            width: 2,
          },
        },
      },
    ]);
  };

  if (loading) return <div className="chart-loading">Loading chart...</div>;

  if (chartData.length === 0) {
    return <div className="chart-empty">No data available</div>;
  }

  return (
    <div className="breed-chart-container">
      <h3>Breed Distribution</h3>
      <Plot
        data={chartData}
        layout={{
          margin: { l: 0, r: 0, t: 40, b: 0 },
        }}
      />
    </div>
  );
};

export default BreedChart;
