import React, { useState } from "react";
import axios from "axios";
import type { AnalysisResult } from "../App";

interface Props {
  onResult: (r: AnalysisResult) => void;
}

const defaults = {
  soil_density: 1800,
  moisture: 0.25,
  slope_angle: 30,
  cohesion: 15,
  friction_angle: 32,
  depth: 2.0,
  pore_pressure_ratio: 0.1,
};

const AnalysisForm: React.FC<Props> = ({ onResult }) => {
  const [form, setForm] = useState(defaults);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) =>
    setForm(prev => ({ ...prev, [e.target.name]: parseFloat(e.target.value) }));

  const handleSubmit = async () => {
    setLoading(true);
    setError(null);
    try {
      const { data } = await axios.post<AnalysisResult>("/api/v1/analyze", {
        ...form,
        include_ai_recommendations: true,
        weather_forecast_days: 3,
      });
      onResult(data);
    } catch (err: unknown) {
      setError("Analysis failed. Check backend connection.");
    } finally {
      setLoading(false);
    }
  };

  const fields: Array<{ key: keyof typeof defaults; label: string; step: number }> = [
    { key: "soil_density",       label: "Soil Density (kg/m³)",  step: 10 },
    { key: "moisture",           label: "Moisture (0–1)",         step: 0.01 },
    { key: "slope_angle",        label: "Slope Angle (°)",        step: 1 },
    { key: "cohesion",           label: "Cohesion kPa",           step: 1 },
    { key: "friction_angle",     label: "Friction Angle (°)",     step: 1 },
    { key: "depth",              label: "Depth (m)",              step: 0.1 },
    { key: "pore_pressure_ratio",label: "Pore Pressure Ratio",    step: 0.01 },
  ];

  return (
    <div>
      <h2 style={{ fontSize: "0.9rem", color: "#94a3b8", marginBottom: 12 }}>SOIL PARAMETERS</h2>
      {fields.map(({ key, label, step }) => (
        <div key={key} style={{ marginBottom: 10 }}>
          <label style={{ fontSize: "0.75rem", color: "#cbd5e1", display: "block", marginBottom: 2 }}>
            {label}
          </label>
          <input
            type="number"
            name={key}
            value={form[key]}
            step={step}
            onChange={handleChange}
            style={{
              width: "100%", padding: "6px 8px",
              background: "#1e293b", border: "1px solid #334155",
              borderRadius: 4, color: "#f1f5f9", fontSize: "0.85rem",
            }}
          />
        </div>
      ))}
      {error && <p style={{ color: "#ef4444", fontSize: "0.8rem", marginTop: 8 }}>{error}</p>}
      <button
        onClick={handleSubmit}
        disabled={loading}
        style={{
          marginTop: 12, width: "100%", padding: "10px",
          background: loading ? "#334155" : "#3b82f6",
          border: "none", borderRadius: 6,
          color: "#fff", fontWeight: 600, cursor: loading ? "not-allowed" : "pointer",
        }}
      >
        {loading ? "Analyzing…" : "⚡ Analyze Foundation"}
      </button>
    </div>
  );
};

export default AnalysisForm;
