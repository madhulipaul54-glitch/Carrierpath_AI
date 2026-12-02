export default function ScoreBadge({ label, score }) {
  let badgeClass = "cp-pill-danger";
  if (score >= 85) badgeClass = "cp-pill-success";
  else if (score >= 70) badgeClass = "cp-pill-purple";
  else if (score >= 50) badgeClass = "cp-pill-warning";

  return <span className={`cp-pill ${badgeClass}`}>{label}</span>;
}
