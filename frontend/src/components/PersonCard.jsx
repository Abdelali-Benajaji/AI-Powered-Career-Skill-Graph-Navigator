export default function PersonCard({ person, selected, onClick }) {
  return (
    <div
      className={`person-card ${selected ? "active" : ""}`}
      onClick={onClick}
    >
      <div className="avatar">
        {person.name.split(" ").map(n => n[0]).join("")}
      </div>
      <div className="info">
        <h3>{person.name}</h3>
        <span>{person.company}</span>
        <span>{person.exp} years exp</span>
      </div>
    </div>
  )
}