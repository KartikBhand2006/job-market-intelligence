
import os
import requests
import re
from dotenv import load_dotenv

load_dotenv(
    os.path.join(
        os.path.dirname(os.path.dirname(__file__)),
        ".env"
    )
)

JOOBLE_API_KEY = os.getenv("JOOBLE_API_KEY")

SKILL_KEYWORDS = [
    "Python", "SQL", "Excel", "Advanced Excel",
    "Power BI", "Tableau", "Statistics",
    "Pandas", "NumPy", "Machine Learning",
    "Data Analysis", "Data Visualization",
    "Communication", "MySQL", "PostgreSQL",
    "AWS", "Azure", "Java", "JavaScript",
    "HTML", "CSS", "React", "Django",
    "FastAPI", "PowerPoint"
]


def extract_skills(text):
    if not text:
        return []

    text_lower = text.lower()

    return [
        skill for skill in SKILL_KEYWORDS
        if re.search(
            r"\b" + re.escape(skill.lower()) + r"\b",
            text_lower
        )
    ]


def search_jooble_jobs(keyword, location):

    if not JOOBLE_API_KEY:
        raise ValueError("Jooble API key not found in .env")

    url = f"https://in.jooble.org/api/{JOOBLE_API_KEY}"

    payload = {
        "keywords": keyword,
        "location": location
    }

    response = requests.post(
        url,
        json=payload,
        timeout=30
    )

    response.raise_for_status()

    data = response.json()

    jobs = []

    for job in data.get("jobs", []):

        description = job.get("snippet", "") or ""

        skills = extract_skills(
            job.get("title", "") + " " + description
        )

        jobs.append({
            "title": job.get("title", "Not specified"),
            "company": job.get("company", "Not specified"),
            "location": job.get("location", location),
            "experience": "Not specified",
            "education": "Not specified",
            "skills": skills,
            "salary": job.get("salary", ""),
            "mode": "Not specified",
            "description": description,
            "link": job.get("link", "")
        })

    return {
        "total_jobs": len(jobs),
        "jobs": jobs
    }
