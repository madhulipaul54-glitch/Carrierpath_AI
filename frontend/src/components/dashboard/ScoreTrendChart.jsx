import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";

export default function ScoreTrendChart({ data }) {
  if (!data || data.length === 0) {
    return (
      <div className="text-center text-muted py-5">
        Upload and analyze a resume to see your ATS score progression over time.
      </div>
    );
  }

  return (
    <div style={{ width: "100%", height: 270 }}>
      <ResponsiveContainer>
        <LineChart data={data} margin={{ top: 10, right: 20, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis dataKey="date" stroke="#64748b" fontSize={12} />
          <YAxis domain={[0, 100]} stroke="#64748b" fontSize={12} />
          <Tooltip
            formatter={(value) => [`${value}/100`, "ATS Score"]}
            labelFormatter={(label, payload) =>
              payload?.[0]?.payload?.role ? `${label} — ${payload[0].payload.role}` : label
            }
          />
          <Line
            type="monotone"
            dataKey="ats_score"
            stroke="#6d28d9"
            strokeWidth={3}
            dot={{ r: 5, fill: "#132247" }}
            activeDot={{ r: 7, fill: "#7c3aed" }}
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}
