from connection import Neo4jConnection

conn = Neo4jConnection()

# ─────────────────────────────────────────
# 1. Get all skills of a person
# ─────────────────────────────────────────
def get_person_skills(person_name):
    with conn.driver.session() as session:
        result = session.run("""
            MATCH (p:Person {name: $name})-[:HAS_SKILL]->(s:Skill)
            RETURN s.name AS skill, s.category AS category
        """, {"name": person_name})
        print(f"\nSkills of {person_name}:")
        for row in result:
            print(f"   • {row['skill']} ({row['category']})")

# ─────────────────────────────────────────
# 2. Get all jobs a person can apply to
#    (they have ALL required skills)
# ─────────────────────────────────────────
def get_matching_jobs(person_name):
    with conn.driver.session() as session:
        result = session.run("""
            MATCH (p:Person {name: $name})-[:HAS_SKILL]->(s:Skill)
                  <-[:REQUIRES_SKILL]-(j:Job)
            WITH p, j, COUNT(s) AS matched_skills
            MATCH (j)-[:REQUIRES_SKILL]->(total:Skill)
            WITH j, matched_skills, COUNT(total) AS total_skills
            WHERE matched_skills = total_skills
            RETURN j.title AS job, j.level AS level
        """, {"name": person_name})
        print(f"\nJobs {person_name} fully qualifies for:")
        rows = list(result)
        if rows:
            for row in rows:
                print(f"   {row['job']} ({row['level']})")
        else:
            print("   No full matches found")

# ─────────────────────────────────────────
# 3. Find skill gaps for a specific job
# ─────────────────────────────────────────
def get_skill_gaps(person_name, job_title):
    with conn.driver.session() as session:
        result = session.run("""
            MATCH (j:Job {title: $job})-[:REQUIRES_SKILL]->(s:Skill)
            WHERE NOT EXISTS {
                MATCH (p:Person {name: $name})-[:HAS_SKILL]->(s)
            }
            RETURN s.name AS missing_skill, s.category AS category
        """, {"name": person_name, "job": job_title})
        print(f"\nSkills {person_name} is missing for '{job_title}':")
        rows = list(result)
        if rows:
            for row in rows:
                print(f"   {row['missing_skill']} ({row['category']})")
        else:
            print("   No gaps! Fully qualified.")

# ─────────────────────────────────────────
# 4. Find people with a specific skill
# ─────────────────────────────────────────
def who_knows(skill_name):
    with conn.driver.session() as session:
        result = session.run("""
            MATCH (p:Person)-[:HAS_SKILL]->(s:Skill {name: $skill})
            RETURN p.name AS person, p.years_experience AS exp
        """, {"skill": skill_name})
        print(f"\nPeople who know {skill_name}:")
        for row in result:
            print(f"   • {row['person']} ({row['exp']} years exp)")

# ─────────────────────────────────────────
# 5. Get full profile of a person
# ─────────────────────────────────────────
def get_profile(person_name):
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
        """, {"name": person_name})
        row = result.single()
        print(f"\nProfile: {row['name']}")
        print(f"   Company     : {row['company']}")
        print(f"   Experience  : {row['exp']} years")
        print(f"   Skills      : {', '.join(row['skills'])}")
        print(f"   Applied to  : {', '.join(row['applied_to'])}")


# ─────────────────────────────────────────
# Run all queries
# ─────────────────────────────────────────
if __name__ == "__main__":
    get_person_skills("Alice Chen")
    get_matching_jobs("Alice Chen")
    get_skill_gaps("Bob Martinez", "ML Engineer")
    who_knows("Machine Learning")
    get_profile("Sara Kim")

    conn.close()