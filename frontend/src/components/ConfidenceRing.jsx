export default function ConfidenceRing({ value }) {
  return (
    <div className="ring" style={{ '--p': value }}>
      <span>{value}%</span>
    </div>
  );
}
