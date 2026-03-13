import { useState, useCallback } from "react";
import axios from "axios";
import type { AnalysisResult } from "../App";

export interface SoilFormData {
  soil_density: number;
  moisture: number;
  slope_angle: number;
  cohesion: number;
  friction_angle: number;
  depth: number;
  pore_pressure_ratio: number;
}

export const useAnalysis = () => {
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const analyze = useCallback(async (data: SoilFormData) => {
    setLoading(true);
    setError(null);
    try {
      const { data: res } = await axios.post<AnalysisResult>("/api/v1/analyze", {
        ...data,
        include_ai_recommendations: true,
        weather_forecast_days: 3,
      });
      setResult(res);
    } catch {
      setError("Analysis failed — check backend.");
    } finally {
      setLoading(false);
    }
  }, []);

  return { result, loading, error, analyze };
};
