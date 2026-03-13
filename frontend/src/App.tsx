import React, { useState } from "react";
import AnalysisForm from "./components/AnalysisForm";
import ResultPanel from "./components/ResultPanel";
import ThreeScene from "./three-scene/ThreeScene";

export interface AnalysisResult {
  factor_of_safety: number;
  risk_level: "stable" | "warning" | "hazard";
  components: {
    normal_stress: number;
    pore_pressure: number;
    shear_stress: number;
    cohesion_contribution: number;
    friction_contribution: number;
  };
  ai_recommendations: Record<string, unknown> | null;
  rainfall_scenarios: Record<string, { fs: number; risk_level: string }> | null;
}

const App: React.FC = () => {
  const [result, setResult] = useState<AnalysisResult | null>(null);

  return (
    <div style={{ display: "grid", gridTemplateColumns: "360px 1fr", minHeight: "100vh" }}>
      {/* Left sidebar */}
      <aside style={{ padding: "24px", borderRight: "1px solid #1e293b", overflowY: "auto" }}>
        <h1 style={{ fontSize: "1.25rem", fontWeight: 700, marginBottom: 4 }}>
          🏗️ Urban Foundation Guardian
        </h1>
        <p style={{ fontSize: "0.8rem", color: "#94a3b8", marginBottom: 24 }}>城市地基守护者</p>
        <AnalysisForm onResult={setResult} />
        {result && <ResultPanel result={result} />}
      </aside>

      {/* 3D canvas */}
      <main>
        <ThreeScene riskLevel={result?.risk_level ?? "stable"} fs={result?.factor_of_safety} />
      </main>
    </div>
  );
};

export default App;
