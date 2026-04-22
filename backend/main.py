from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from connection import Neo4jConnection
from groq import Groq
from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI()
client = Groq()
conn = Neo4jConnection()

# Allow React frontend to talk to this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────
# GET /people  → list all people
# ─────────────────────────────────────────
@app.get("/people")
def get_people():
    with conn.driver.session() as session:
        result = session.run("""
            MATCH (p:Person)
            OPTIONAL MATCH (p)-[:WORKS_AT]->(c:Company)
            RETURN p.name AS name,
                   p.email AS email,
                   p.years_experience AS exp,
                   c.name AS company
        """)
        return [dict(r) for r in result]

# ─────────────────────────────────────────
# GET /person/{name}/profile
# ─────────────────────────────────────────
@app.get("/person/{name}/profile")
def get_profile(name: str):
    with conn.driver.session() as session:
        result = session.run("""
            MATCH (p:Person {name: $name})
            OPTIONAL MATCH (p)-[:WORKS_AT]->(c:Company)
            OPTIONAL MATCH (p)-[:HAS_SKILL]->(s:Skill)
            OPTIONAL MATCH (p)-[:APPLIED_TO]->(j:Job)
            RETURN p.name AS name,
                   p.years_experience AS exp,
                   c.name AS company,
                   COLLECT(DISTINCT s.name) AS skills,
                   COLLECT(DISTINCT j.title) AS applied_to
        """, {"name": name})
        row = result.single()
        return dict(row)

# ─────────────────────────────────────────
# GET /person/{name}/gaps/{job}
# ─────────────────────────────────────────
@app.get("/person/{name}/gaps/{job}")
def get_gaps(name: str, job: str):
    with conn.driver.session() as session:
        result = session.run("""
            MATCH (j:Job {title: $job})-[:REQUIRES_SKILL]->(s:Skill)
            WHERE NOT EXISTS {
                MATCH (p:Person {name: $name})-[:HAS_SKILL]->(s)
            }
            RETURN s.name AS missing, s.category AS category
        """, {"name": name, "job": job})
        return [dict(r) for r in result]

# ─────────────────────────────────────────
# GET /person/{name}/matching-jobs
# ─────────────────────────────────────────
@app.get("/person/{name}/matching-jobs")
def matching_jobs(name: str):
    with conn.driver.session() as session:
        result = session.run("""
            MATCH (p:Person {name: $name})-[:HAS_SKILL]->(s:Skill)
                  <-[:REQUIRES_SKILL]-(j:Job)
            WITH p, j, COUNT(s) AS matched
            MATCH (j)-[:REQUIRES_SKILL]->(t:Skill)
            WITH j, matched, COUNT(t) AS total
            WHERE matched = total
            RETURN j.title AS title, j.level AS level
        """, {"name": name})
        return [dict(r) for r in result]

# ─────────────────────────────────────────
# GET /person/{name}/ai-advice
# ─────────────────────────────────────────
@app.get("/person/{name}/ai-advice")
def ai_advice(name: str):
    with conn.driver.session() as session:
        # Skills
        skills_res = session.run("""
            MATCH (p:Person {name: $name})-[:HAS_SKILL]->(s:Skill)
            RETURN s.name AS skill, s.category AS category
        """, {"name": name})
        skills = [f"{r['skill']} ({r['category']})" for r in skills_res]

        # Applied jobs
        applied_res = session.run("""
            MATCH (p:Person {name: $name})-[:APPLIED_TO]->(j:Job)
            RETURN j.title AS job, j.level AS level
        """, {"name": name})
        applied = [f"{r['job']} ({r['level']})" for r in applied_res]

        # Experience
        exp_res = session.run("""
            MATCH (p:Person {name: $name})
            RETURN p.years_experience AS exp
        """, {"name": name})
        exp = exp_res.single()["exp"]

        # Skill gaps
        gaps = {}
        for job in applied:
            job_title = job.split(" (")[0]
            gap_res = session.run("""
                MATCH (j:Job {title: $job})-[:REQUIRES_SKILL]->(s:Skill)
                WHERE NOT EXISTS {
                    MATCH (p:Person {name: $name})-[:HAS_SKILL]->(s)
                }
                RETURN s.name AS missing
            """, {"name": name, "job": job_title})
            missing = [r["missing"] for r in gap_res]
            if missing:
                gaps[job_title] = missing

    prompt = f"""
You are an expert career advisor. Based on this profile from a skill graph:

Name: {name}
Experience: {exp} years
Skills: {', '.join(skills)}
Applied To: {', '.join(applied)}
Skill Gaps: {gaps}

Provide:
1. Short profile assessment
2. Top 3 skills to learn next
3. 3-step career action plan
4. One motivational insight

Be concise and practical.
    """

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1024
    )

    return {"advice": response.choices[0].message.content}