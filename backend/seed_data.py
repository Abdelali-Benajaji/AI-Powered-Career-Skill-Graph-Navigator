from connection import Neo4jConnection

def clear_database(session):
    session.run("MATCH (n) DETACH DELETE n")
    print("Database cleared")

def create_skills(session):
    skills = [
        {"name": "Python",          "category": "Programming"},
        {"name": "SQL",             "category": "Data"},
        {"name": "Machine Learning","category": "AI"},
        {"name": "Docker",          "category": "DevOps"},
        {"name": "React",           "category": "Frontend"},
        {"name": "Data Analysis",   "category": "Data"},
    ]
    for skill in skills:
        session.run("""
            CREATE (:Skill {name: $name, category: $category})
        """, skill)
    print("Skills created")

def create_companies(session):
    companies = [
        {"name": "Google",  "industry": "Tech"},
        {"name": "OpenAI",  "industry": "AI"},
        {"name": "Spotify", "industry": "Tech"},
    ]
    for company in companies:
        session.run("""
            CREATE (:Company {name: $name, industry: $industry})
        """, company)
    print("Companies created")

def create_jobs(session):
    jobs = [
        {"title": "Data Scientist",    "level": "Senior"},
        {"title": "ML Engineer",       "level": "Mid"},
        {"title": "Backend Developer", "level": "Junior"},
    ]
    for job in jobs:
        session.run("""
            CREATE (:Job {title: $title, level: $level})
        """, job)
    print("Jobs created")

def create_people(session):
    people = [
        {"name": "Alice Chen",    "email": "alice@email.com",  "years_experience": 5},
        {"name": "Bob Martinez",  "email": "bob@email.com",    "years_experience": 2},
        {"name": "Sara Kim",      "email": "sara@email.com",   "years_experience": 8},
    ]
    for person in people:
        session.run("""
            CREATE (:Person {name: $name, email: $email, years_experience: $years_experience})
        """, person)
    print("People created")

def create_relationships(session):
    # Person HAS_SKILL
    person_skills = [
        ("Alice Chen",   "Python"),
        ("Alice Chen",   "Machine Learning"),
        ("Alice Chen",   "SQL"),
        ("Bob Martinez", "Python"),
        ("Bob Martinez", "React"),
        ("Bob Martinez", "Docker"),
        ("Sara Kim",     "Machine Learning"),
        ("Sara Kim",     "SQL"),
        ("Sara Kim",     "Data Analysis"),
    ]
    for person, skill in person_skills:
        session.run("""
            MATCH (p:Person {name: $person}), (s:Skill {name: $skill})
            CREATE (p)-[:HAS_SKILL]->(s)
        """, {"person": person, "skill": skill})

    # Person WORKS_AT
    works_at = [
        ("Alice Chen",    "Google"),
        ("Bob Martinez",  "Spotify"),
        ("Sara Kim",      "OpenAI"),
    ]
    for person, company in works_at:
        session.run("""
            MATCH (p:Person {name: $person}), (c:Company {name: $company})
            CREATE (p)-[:WORKS_AT]->(c)
        """, {"person": person, "company": company})

    # Company OFFERS_JOB
    offers = [
        ("Google",  "Data Scientist"),
        ("OpenAI",  "ML Engineer"),
        ("Spotify", "Backend Developer"),
    ]
    for company, job in offers:
        session.run("""
            MATCH (c:Company {name: $company}), (j:Job {title: $job})
            CREATE (c)-[:OFFERS_JOB]->(j)
        """, {"company": company, "job": job})

    # Job REQUIRES_SKILL
    requirements = [
        ("Data Scientist",    "Python"),
        ("Data Scientist",    "SQL"),
        ("Data Scientist",    "Machine Learning"),
        ("ML Engineer",       "Python"),
        ("ML Engineer",       "Machine Learning"),
        ("Backend Developer", "Python"),
        ("Backend Developer", "Docker"),
        ("Backend Developer", "React"),
    ]
    for job, skill in requirements:
        session.run("""
            MATCH (j:Job {title: $job}), (s:Skill {name: $skill})
            CREATE (j)-[:REQUIRES_SKILL]->(s)
        """, {"job": job, "skill": skill})

    # Person APPLIED_TO
    applied = [
        ("Alice Chen",   "ML Engineer"),
        ("Bob Martinez", "Backend Developer"),
        ("Sara Kim",     "Data Scientist"),
    ]
    for person, job in applied:
        session.run("""
            MATCH (p:Person {name: $person}), (j:Job {title: $job})
            CREATE (p)-[:APPLIED_TO]->(j)
        """, {"person": person, "job": job})

    print("Relationships created")


# Run everything
if __name__ == "__main__":
    conn = Neo4jConnection()
    with conn.driver.session() as session:
        clear_database(session)
        create_skills(session)
        create_companies(session)
        create_jobs(session)
        create_people(session)
        create_relationships(session)
    conn.close()
    print("\nGraph is ready!")