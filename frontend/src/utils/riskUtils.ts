export const RISK_COLORS = {
  stable:  "#22c55e",
  warning: "#f59e0b",
  hazard:  "#ef4444",
} as const;

export type RiskLevel = keyof typeof RISK_COLORS;

export const getRiskLabel = (fs: number): RiskLevel => {
  if (fs > 1.5)  return "stable";
  if (fs > 1.0)  return "warning";
  return "hazard";
};

export const formatFs = (fs: number): string => fs.toFixed(4);
