import { useState, useEffect } from "react"
import axios from "axios"
import PersonCard from "./components/PersonCard"
import ProfilePanel from "./components/ProfilePanel"
import "./App.css"

const API = "http://localhost:9000"

export default function App() {
  const [people, setPeople] = useState([])
  const [selected, setSelected] = useState(null)

  useEffect(() => {
    axios.get(`${API}/people`).then(r => setPeople(r.data))
  }, [])

  return (
    <div className="app">
      <header>
        <h1>Career & Skill Graph Navigator</h1>
        <p>AI-powered career insights from your Neo4j graph</p>
      </header>

      <main>
        <section className="people-list">
          <h2>People</h2>
          {people.map(p => (
            <PersonCard
              key={p.name}
              person={p}
              selected={selected?.name === p.name}
              onClick={() => setSelected(p)}
            />
          ))}
        </section>

        <section className="profile-panel">
          {selected
            ? <ProfilePanel name={selected.name} api={API} />
            : <div className="empty">← Select a person to explore</div>
          }
        </section>
      </main>
    </div>
  )
}