import React from "react";
import type { AnalysisResult } from "../App";

interface Props { result: AnalysisResult }

const RISK_COLORS = { stable: "#22c55e", warning: "#f59e0b", hazard: "#ef4444" };

const ResultPanel: React.FC<Props> = ({ result }) => {
  const color = RISK_COLORS[result.risk_level];
  const ai = result.ai_recommendations as Record<string, unknown> | null;

  return (
    <div style={{ marginTop: 24 }}>
      <div style={{
        padding: 16, borderRadius: 8,
        background: "#1e293b", border: `1px solid ${color}`,
      }}>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <span style={{ fontSize: "0.8rem", color: "#94a3b8" }}>Factor of Safety</span>
          <span style={{ fontSize: "1.5rem", fontWeight: 700, color }}>
            {result.factor_of_safety}
          </span>
        </div>
        <div style={{
          marginTop: 8, padding: "4px 8px", borderRadius: 4,
          background: color + "22", color, fontWeight: 600,
          fontSize: "0.8rem", textTransform: "uppercase", display: "inline-block",
        }}>
          {result.risk_level}
        </div>
      </div>

      {/* Stress components */}
      <div style={{ marginTop: 12 }}>
        <h3 style={{ fontSize: "0.75rem", color: "#94a3b8", marginBottom: 6 }}>STRESS COMPONENTS</h3>
        {Object.entries(result.components).map(([k, v]) => (
          <div key={k} style={{ display: "flex", justifyContent: "space-between", fontSize: "0.78rem", marginBottom: 3 }}>
            <span style={{ color: "#94a3b8" }}>{k.replace(/_/g, " ")}</span>
            <span style={{ color: "#e2e8f0" }}>{typeof v === "number" ? v.toFixed(3) : v}</span>
          </div>
        ))}
      </div>

      {/* Rainfall scenarios */}
      {result.rainfall_scenarios && (
        <div style={{ marginTop: 12 }}>
          <h3 style={{ fontSize: "0.75rem", color: "#94a3b8", marginBottom: 6 }}>RAINFALL SCENARIOS</h3>
          {Object.entries(result.rainfall_scenarios).map(([k, v]) => (
            <div key={k} style={{ display: "flex", justifyContent: "space-between", fontSize: "0.78rem", marginBottom: 3 }}>
              <span style={{ color: "#94a3b8" }}>{k.replace(/_/g, " ")}</span>
              <span style={{ color: RISK_COLORS[v.risk_level as keyof typeof RISK_COLORS] ?? "#e2e8f0" }}>
                {v.fs.toFixed(3)}
              </span>
            </div>
          ))}
        </div>
      )}

      {/* AI recommendations */}
      {ai && (
        <div style={{ marginTop: 12, padding: 12, background: "#1e293b", borderRadius: 6, border: "1px solid #334155" }}>
          <h3 style={{ fontSize: "0.75rem", color: "#94a3b8", marginBottom: 6 }}>AI RECOMMENDATIONS</h3>
          <p style={{ fontSize: "0.78rem", color: "#e2e8f0", marginBottom: 8 }}>
            {ai.risk_summary as string}
          </p>
          {(ai.recommendations as Array<Record<string, unknown>>)?.map((rec, i) => (
            <div key={i} style={{
              marginBottom: 6, padding: 8,
              background: "#0f172a", borderRadius: 4,
              borderLeft: `3px solid ${rec.priority === "critical" ? "#ef4444" : rec.priority === "high" ? "#f59e0b" : "#3b82f6"}`,
            }}>
              <p style={{ fontSize: "0.75rem", fontWeight: 600, color: "#f1f5f9" }}>
                [{rec.priority as string}] {rec.type as string}
              </p>
              <p style={{ fontSize: "0.72rem", color: "#94a3b8", marginTop: 2 }}>{rec.description as string}</p>
              <p style={{ fontSize: "0.72rem", color: "#22c55e", marginTop: 2 }}>
                +{(rec.expected_fs_improvement as number).toFixed(2)} Fs  |  ~${(rec.estimated_cost_usd as number).toLocaleString()}
              </p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default ResultPanel;
