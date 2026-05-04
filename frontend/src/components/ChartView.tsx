import React from 'react';
import Plot from 'react-plotly.js';

interface ChartViewProps {
  chartData?: any;
  chartImage?: string | null;
}

const ChartView: React.FC<ChartViewProps> = ({ chartData, chartImage }) => {
  if (!chartData && !chartImage) return null;

  return (
    <div className="chart-section">
      {chartImage ? (
        <img
          src={`data:image/png;base64,${chartImage}`}
          alt="Data chart"
          className="chart-image"
        />
      ) : (
        <div className="plot-wrapper">
          <Plot
            data={chartData.data}
            layout={chartData.layout}
            className="plotly-chart"
          />
        </div>
      )}
    </div>
  );
};

export default ChartView;