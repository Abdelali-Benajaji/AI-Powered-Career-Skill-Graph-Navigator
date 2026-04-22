from groq import Groq
from dotenv import load_dotenv
from queries import get_skill_gaps, get_person_skills, get_matching_jobs
from connection import Neo4jConnection

load_dotenv()

client = Groq()
conn = Neo4jConnection()

# ─────────────────────────────────────────
# Helper — fetch raw data from graph
# ─────────────────────────────────────────
def fetch_person_data(person_name):
    with conn.driver.session() as session:

        # Skills the person has
        skills_result = session.run("""
            MATCH (p:Person {name: $name})-[:HAS_SKILL]->(s:Skill)
            RETURN s.name AS skill, s.category AS category
        """, {"name": person_name})
        skills = [f"{r['skill']} ({r['category']})" for r in skills_result]

        # Jobs they applied to + gaps
        applied_result = session.run("""
            MATCH (p:Person {name: $name})-[:APPLIED_TO]->(j:Job)
            RETURN j.title AS job, j.level AS level
        """, {"name": person_name})
        applied = [f"{r['job']} ({r['level']})" for r in applied_result]

        # Skill gaps for applied jobs
        gaps = {}
        for job in applied:
            job_title = job.split(" (")[0]
            gap_result = session.run("""
                MATCH (j:Job {title: $job})-[:REQUIRES_SKILL]->(s:Skill)
                WHERE NOT EXISTS {
                    MATCH (p:Person {name: $name})-[:HAS_SKILL]->(s)
                }
                RETURN s.name AS missing
            """, {"name": person_name, "job": job_title})
            missing = [r["missing"] for r in gap_result]
            if missing:
                gaps[job_title] = missing

        # Experience
        exp_result = session.run("""
            MATCH (p:Person {name: $name})
            RETURN p.years_experience AS exp
        """, {"name": person_name})
        exp = exp_result.single()["exp"]

        return {
            "name": person_name,
            "experience": exp,
            "skills": skills,
            "applied_to": applied,
            "skill_gaps": gaps
        }

# ─────────────────────────────────────────
# Core AI advisor function
# ─────────────────────────────────────────
def ai_career_advice(person_name):
    print(f"\nGenerating AI career advice for {person_name}...\n")

    # 1. Pull data from Neo4j
    data = fetch_person_data(person_name)

    # 2. Build prompt with graph data
    prompt = f"""
You are an expert career advisor. Based on the following profile from a skill graph database, 
give personalized career advice.

Name: {data['name']}
Years of Experience: {data['experience']}
Current Skills: {', '.join(data['skills'])}
Jobs Applied To: {', '.join(data['applied_to'])}
Skill Gaps: {data['skill_gaps']}

Please provide:
1. A short assessment of their current profile
2. Specific skills they should learn next (based on their gaps)
3. A realistic 3-step career action plan
4. One motivational insight

Keep it concise, practical and encouraging.
    """

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",   # or "mixtral-8x7b-32768"
        messages=[{"role": "user", "content": prompt}],
        max_tokens=1024
    )

    # 4. Print the response
    print("─" * 50)
    print(response.choices[0].message.content)
    print("─" * 50)

# ─────────────────────────────────────────
# Run for all 3 people
# ─────────────────────────────────────────
if __name__ == "__main__":
    for person in ["Alice Chen", "Bob Martinez", "Sara Kim"]:
        ai_career_advice(person)
        print("\n")

    conn.close()