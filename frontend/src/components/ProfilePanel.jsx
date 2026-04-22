import { useState, useEffect } from "react"
import axios from "axios"

export default function ProfilePanel({ name, api }) {
  const [profile, setProfile]       = useState(null)
  const [jobs, setJobs]             = useState([])
  const [advice, setAdvice]         = useState("")
  const [loadingAI, setLoadingAI]   = useState(false)
  const [activeTab, setActiveTab]   = useState("profile")

  useEffect(() => {
    setProfile(null)
    setJobs([])
    setAdvice("")
    setActiveTab("profile")

    const encodedName = encodeURIComponent(name)
    axios.get(`${api}/person/${encodedName}/profile`)
      .then(r => setProfile(r.data))
    axios.get(`${api}/person/${encodedName}/matching-jobs`)
      .then(r => setJobs(r.data))
  }, [name])

  const fetchAdvice = async () => {
    setLoadingAI(true)
    setActiveTab("ai")
    const encodedName = encodeURIComponent(name)
    const r = await axios.get(`${api}/person/${encodedName}/ai-advice`)
    setAdvice(r.data.advice)
    setLoadingAI(false)
  }

  if (!profile) return <div className="loading">Loading...</div>

  return (
    <div className="profile-panel-inner">

      {/* Header */}
      <div className="profile-header">
        <div className="avatar large">
          {name.split(" ").map(n => n[0]).join("")}
        </div>
        <div>
          <h2>{profile.name}</h2>
          <p>{profile.company} · {profile.exp} years experience</p>
        </div>
      </div>

      {/* Tabs */}
      <div className="tabs">
        {["profile", "jobs", "ai"].map(tab => (
          <button
            key={tab}
            className={activeTab === tab ? "active" : ""}
            onClick={() => tab === "ai" ? fetchAdvice() : setActiveTab(tab)}
          >
            {tab === "profile" && "Profile"}
            {tab === "jobs"    && "Matching Jobs"}
            {tab === "ai"      && "AI Advice"}
          </button>
        ))}
      </div>

      {/* Tab Content */}
      <div className="tab-content">

        {activeTab === "profile" && (
          <div>
            <h3>Skills</h3>
            <div className="tags">
              {profile.skills.map(s => (
                <span key={s} className="tag skill">{s}</span>
              ))}
            </div>
            <h3>Applied To</h3>
            <div className="tags">
              {profile.applied_to.map(j => (
                <span key={j} className="tag job">{j}</span>
              ))}
            </div>
          </div>
        )}

        {activeTab === "jobs" && (
          <div>
            <h3>Fully Qualified For</h3>
            {jobs.length > 0 ? (
              <div className="job-list">
                {jobs.map(j => (
                  <div key={j.title} className="job-item">
                    <span className="job-title">{j.title}</span>
                    <span className={`badge ${j.level.toLowerCase()}`}>
                      {j.level}
                    </span>
                  </div>
                ))}
              </div>
            ) : (
              <p className="muted">No full matches — check skill gaps</p>
            )}
          </div>
        )}

        {activeTab === "ai" && (
          <div className="ai-advice">
            {loadingAI
              ? <div className="loading">Generating advice...</div>
              : <pre>{advice}</pre>
            }
          </div>
        )}

      </div>
    </div>
  )
}