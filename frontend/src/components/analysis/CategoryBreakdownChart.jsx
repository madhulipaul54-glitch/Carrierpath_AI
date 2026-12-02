import {
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { getScoreColor } from "../../utils/formatters";

export default function CategoryBreakdownChart({ atsDetail }) {
  if (!atsDetail) return null;

  const data = [
    { name: "Keywords (25%)", score: atsDetail.keyword_match_score },
    { name: "Tech Skills (25%)", score: atsDetail.technical_skills_score },
    { name: "Projects (15%)", score: atsDetail.project_relevance_score },
    { name: "Education (10%)", score: atsDetail.education_match_score },
    { name: "Experience (10%)", score: atsDetail.experience_relevance_score },
    { name: "Structure (10%)", score: atsDetail.resume_structure_score },
    { name: "Readability (5%)", score: atsDetail.readability_formatting_score },
  ];

  return (
    <div style={{ width: "100%", height: 300 }}>
      <ResponsiveContainer>
        <BarChart data={data} layout="vertical" margin={{ top: 5, right: 25, left: 20, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e2e8f0" />
          <XAxis type="number" domain={[0, 100]} fontSize={12} />
          <YAxis type="category" dataKey="name" width={125} fontSize={12} />
          <Tooltip formatter={(val) => [`${val}/100`, "Category Score"]} />
          <Bar dataKey="score" radius={[0, 6, 6, 0]} barSize={20}>
            {data.map((entry, idx) => (
              <Cell key={idx} fill={getScoreColor(entry.score)} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}
