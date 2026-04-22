# Career & Skill Graph Navigator

An AI-powered web application that leverages Neo4j graph database technology to provide personalized career insights, skill matching, and intelligent career guidance. Built with **FastAPI**, **React**, and powered by **Groq LLaMA 3.3** for AI-driven recommendations.

---

## Features

- **Person Discovery** — Browse and explore people in the system with their profiles
- **Skill Profiles** — View comprehensive skill inventories with categories and expertise levels
- **Job Matching** — Find jobs where you have all required skills (zero skill gaps)
- **Skill Gap Analysis** — Identify exactly which skills you're missing for target roles
- **AI Career Advice** — Get personalized, LLM-generated career guidance using Groq API
  - Profile assessment
  - Top 3 skills to learn next
  - 3-step career action plan
  - Motivational insights

---

## Architecture

### **Two-Tier Application**

```
┌─────────────────────────────────────────────────────┐
│  Frontend (React 19 + Vite)                         │
│  - Person discovery & selection                     │
│  - Skill profile viewer                             │
│  - Job matching dashboard                           │
│  - AI advice viewer                                 │
└─────────────────────┬───────────────────────────────┘
                      │ HTTP/REST (localhost:9000)
┌─────────────────────▼───────────────────────────────┐
│  Backend (FastAPI on Uvicorn)                       │
│  - /people — list all people                        │
│  - /person/{name}/profile — full profile            │
│  - /person/{name}/matching-jobs — skill matches     │
│  - /person/{name}/gaps/{job} — missing skills       │
│  - /person/{name}/ai-advice — LLM guidance          │
└─────────────────────┬───────────────────────────────┘
                      │ Cypher Queries
┌─────────────────────▼───────────────────────────────┐
│  Neo4j Graph Database                               │
│  ├─ :Person nodes (Alice, Bob, Sara)                │
│  ├─ :Skill nodes (Python, ML, Docker, React...)     │
│  ├─ :Job nodes (Data Scientist, ML Engineer...)     │
│  ├─ :Company nodes (Google, OpenAI, Spotify)        │
│  └─ Relationships (HAS_SKILL, APPLIED_TO, etc)      │
└─────────────────────────────────────────────────────┘
```

### **External Service**

```
           ┌──────────────────────┐
           │  Groq API            │
           │  (LLaMA 3.3 70B)     │
           │  AI Career Advice    │
           └──────────────────────┘
                    ▲
                    │ Structured Prompts
                    │
           Backend AI Advisor
```

---

## Project Structure

```
Neo4J_Project/
├── backend/
│   ├── main.py                 # FastAPI REST API server
│   ├── ai_advisor.py           # AI career advice generator
│   ├── connection.py           # Neo4j connection manager
│   ├── queries.py              # Reusable Cypher queries
│   ├── seed_data.py            # Database initialization with sample data
│   └── requirements.txt         # Python dependencies
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx             # Main layout (people list + profile panel)
│   │   ├── App.css             # Dark mode styling
│   │   ├── main.jsx            # React entry point
│   │   └── components/
│   │       ├── PersonCard.jsx  # Person list item component
│   │       └── ProfilePanel.jsx # Detailed profile viewer with tabs
│   ├── package.json            # Node dependencies (React, Vite, Axios)
│   ├── vite.config.js          # Vite build configuration
│   └── index.html              # HTML template
│
└── README.md                   # This file
```

---

## Tech Stack

### **Backend**
| Technology | Purpose |
|-----------|---------|
| **FastAPI** | Modern async Python web framework with auto-documentation |
| **Neo4j Database** | Graph database for relationship queries |
| **neo4j-python-driver** | Official Python driver for Neo4j |
| **Groq API** | LLM API for AI-powered career advice |
| **Uvicorn** | ASGI production server |
| **python-dotenv** | Environment variable management |

### **Frontend**
| Technology | Purpose |
|-----------|---------|
| **React 19** | Modern component-based UI library |
| **Vite** | Lightning-fast build tool and dev server |
| **Axios** | Promise-based HTTP client for API calls |
| **ESLint** | Code quality and consistency linting |
| **CSS3** | Custom dark-mode styling |

---

## Getting Started

### **Prerequisites**

- Python 3.9+
- Node.js 18+
- Neo4j database (local or cloud instance)
- Groq API key (free at https://console.groq.com)

### **Docker Neo4j Image**

```bash
docker run   --name neo4j   -p 7474:7474 -p 7687:7687   -e NEO4J_AUTH=neo4j/password123   neo4j:latest
```

### **1. Clone & Navigate**

```bash
cd Neo4J_Project
```

### **2. Backend Setup**

#### Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

#### Configure Environment Variables

Create a `.env` file in the `backend/` directory:

```bash
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_password_here
GROQ_API_KEY=your_groq_api_key_here
```

#### Initialize Database

Populate Neo4j with sample data:

```bash
python seed_data.py
```

This creates:
- **3 People**: Alice Chen (5yr exp), Bob Martinez (2yr exp), Sara Kim (8yr exp)
- **3 Companies**: Google, OpenAI, Spotify
- **6 Skills**: Python, SQL, Machine Learning, Docker, React, Data Analysis
- **3 Jobs**: Data Scientist (Senior), ML Engineer (Mid), Backend Developer (Junior)
- **All Relationships**: Skills they have, jobs they applied to, companies they work for

#### Start Backend Server

```bash
pip install uvicorn
uvicorn main:app --reload
```

Backend runs on: **http://localhost:9000**

API documentation available at: **http://localhost:9000/docs**

### **3. Frontend Setup**

In a new terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend runs on: **http://localhost:5173**

---

## API Endpoints

### **People Management**

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/people` | Get list of all people with basic info |
| `GET` | `/person/{name}/profile` | Get complete profile (skills, experience, company) |

### **Job & Skill Analysis**

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/person/{name}/matching-jobs` | Jobs where person has ALL required skills |
| `GET` | `/person/{name}/gaps/{job}` | Missing skills for a specific job |

### **AI Career Guidance**

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/person/{name}/ai-advice` | Get LLM-generated personalized career advice |

### **Example Requests**

```bash
# Get all people
curl http://localhost:9000/people

# Get Alice Chen's profile
curl "http://localhost:9000/person/Alice Chen/profile"

# Get jobs matching Alice's skills
curl "http://localhost:9000/person/Alice Chen/matching-jobs"

# Get skill gaps for a job
curl "http://localhost:9000/person/Alice Chen/gaps/Data Scientist"

# Get AI-generated career advice
curl "http://localhost:9000/person/Alice Chen/ai-advice"
```

---

## How AI Advice Works

The AI career advisor generates personalized guidance through these steps:

### **1. Data Collection**
Fetches from Neo4j:
- Person's name, years of experience
- All skills with categories (Programming, Data, AI, DevOps, Frontend)
- All jobs they've applied to with levels
- Skill gaps for each applied job

### **2. Prompt Construction**
Builds structured prompt with:
```
Profile Section:
- Name: [Name]
- Experience: [X Years]
- Current Skills: [Skill List with Categories]
- Applied Jobs: [Job List with Levels]
- Missing Skills: [Skill Gaps per Job]
```

### **3. LLM Processing**
Sends to Groq API using **LLaMA 3.3 70B**:
- Model: `llama-3.3-70b-versatile`
- Temperature: Optimized for balance
- Max tokens: 1024

### **4. Response Generation**
Returns structured advice:
```
Profile Assessment
[AI analysis of current profile]

Top Skills to Learn
1. [Skill]
2. [Skill]
3. [Skill]

3-Step Career Action Plan
1. [Step]
2. [Step]
3. [Step]

Motivational Insight
[Encouragement and guidance]
```

---

## Database Schema

### **Node Types**

```cypher
:Person {
  name: String (unique),
  email: String,
  years_experience: Integer,
  current_company: String
}

:Skill {
  name: String (unique),
  category: String  # Programming, Data, AI, DevOps, Frontend
}

:Job {
  title: String (unique),
  level: String  # Junior, Mid, Senior
}

:Company {
  name: String (unique),
  industry: String
}
```

### **Relationship Types**

| Type | From | To | Meaning |
|------|------|-----|---------|
| `HAS_SKILL` | Person | Skill | Person possesses this skill |
| `APPLIED_TO` | Person | Job | Person applied for this job |
| `WORKS_AT` | Person | Company | Person works at this company |
| `REQUIRES_SKILL` | Job | Skill | Job requires this skill |
| `OFFERS_JOB` | Company | Job | Company offers this job |

### **Sample Query: Find Job Matches**

```cypher
MATCH (p:Person {name: "Alice Chen"})-[:HAS_SKILL]->(s:Skill)
MATCH (j:Job)-[:REQUIRES_SKILL]->(s)
WITH j, COUNT(s) as matched_skills
WHERE matched_skills = SIZE((j)-[:REQUIRES_SKILL]->(:Skill))
RETURN j
```

---

## Key Components

### **Frontend Components**

#### **App.jsx**
Main layout with two-column design:
- **Left Column**: PersonCard list (selectable)
- **Right Column**: ProfilePanel (dynamic content)

#### **ProfilePanel.jsx**
Three-tab interface:
1. **Profile Tab**: Skills and applied jobs
2. **Matching Jobs Tab**: Jobs with zero skill gaps
3. **AI Advice Tab**: LLM-generated guidance (lazy-loaded)

### **Backend Modules**

#### **main.py**
- FastAPI application setup
- CORS configuration for frontend
- All REST endpoints
- Session management for Neo4j queries

#### **ai_advisor.py**
- `fetch_person_data()` — Collects comprehensive person data from Neo4j
- `ai_career_advice()` — Generates AI-powered recommendations
- Can be run standalone: `python ai_advisor.py`

#### **queries.py**
- `get_person_skills()` — All skills with categories
- `get_matching_jobs()` — Jobs with all required skills
- `get_skill_gaps()` — Missing skills for target job
- `who_knows()` — People with specific skill
- `get_profile()` — Complete profile overview

#### **connection.py**
- `Neo4jConnection` class
- Connection pooling and management
- Session handling for queries

---

## Environment Variables

Create `.env` in `backend/` directory:

```env
# Neo4j Connection
NEO4J_URI=bolt://localhost:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=your_secure_password

# Groq API
GROQ_API_KEY=your_api_key_from_groq
```

**Getting Your Keys:**
- **Neo4j**: Local instance or create free account at https://neo4j.com
- **Groq API**: Sign up free at https://console.groq.com/keys

---

## Sample Data

The `seed_data.py` initializes the database with:

### **People**
- **Alice Chen** — 5 years experience, Google
  - Skills: Python, ML, SQL, Data Analysis
  - Applied to: Data Scientist role
  
- **Bob Martinez** — 2 years experience, OpenAI
  - Skills: Python, React, Docker
  - Applied to: Backend Developer role
  
- **Sara Kim** — 8 years experience, Spotify
  - Skills: SQL, Python, Data Analysis, ML
  - Applied to: ML Engineer role

### **Jobs**
- **Data Scientist** (Senior) — Requires: Python, ML, SQL
- **ML Engineer** (Mid) — Requires: Python, ML, Docker
- **Backend Developer** (Junior) — Requires: Python, Docker, React

---

## Workflow Example

### **Scenario: Alice Chen Wants Career Guidance**

1. **Frontend Load** → User sees list of people, clicks "Alice Chen"
2. **Profile Tab** → See Alice's 4 skills and jobs she applied to
3. **Matching Jobs Tab** → See which roles she qualifies for (full skill match)
4. **Gap Analysis** → Identify specific missing skills for target roles
5. **AI Advice Tab** → Click to generate personalized career guidance
   - Backend fetches all Alice data
   - Calls Groq LLaMA 3.3 with structured prompt
   - Shows assessment, recommended skills, action plan, motivation

---

## Troubleshooting

### **Backend Won't Start**
```bash
# Check Neo4j is running
curl http://localhost:7687

# Verify .env file exists with correct credentials
# Try running seed_data.py to test connection
python seed_data.py
```

### **Frontend Can't Connect to Backend**
- Verify backend is running on port 9000
- Check CORS is enabled in `main.py`
- Open browser console (F12) for network errors

### **AI Advice Not Generating**
- Verify `GROQ_API_KEY` is set in `.env`
- Check Groq API key is valid at https://console.groq.com
- Ensure account has API quota remaining

### **Neo4j Connection Errors**
- Verify Neo4j is running: `cypher-shell -u neo4j -p password`
- Check `NEO4J_URI`, `NEO4J_USER`, `NEO4J_PASSWORD` in `.env`
- Ensure credentials match your Neo4j instance

---

## Extending the Project

### **Add More People**
Edit `seed_data.py` and add to the `seed_data()` function

### **Add New Skills**
Create `:Skill` nodes with categories in Neo4j

### **Create Custom Queries**
Add new functions to `queries.py` and expose via FastAPI endpoints in `main.py`

### **Customize AI Advice**
Modify the prompt template in `ai_advisor.py` (the `prompt = f"""..."""` string)

### **Change Styling**
Edit `App.css` for light mode, different color scheme, or responsive adjustments

---

## License

This project is open source and available under the MIT License.

---

## Support & Contribution

For issues, feature requests, or contributions:
1. Check existing documentation above
2. Review troubleshooting section
3. Test with sample data first

---

## Resources

- **Neo4j Documentation**: https://neo4j.com/docs/
- **FastAPI Guide**: https://fastapi.tiangolo.com/
- **React Documentation**: https://react.dev/
- **Groq API**: https://console.groq.com/
- **Vite Guide**: https://vitejs.dev/

---

**Happy exploring!**

*Built with care using Neo4j, FastAPI, React, and Groq AI*
