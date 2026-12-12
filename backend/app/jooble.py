
import os
import re
import requests
from dotenv import load_dotenv

# Load environment variables
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(BASE_DIR, ".env"))

JOOBLE_API_KEY = os.getenv("JOOBLE_API_KEY")

JOOBLE_URL = (
    f"https://in.jooble.org/api/{JOOBLE_API_KEY}"
    if JOOBLE_API_KEY else None
)

SKILL_KEYWORDS = [
    "Python",
    "SQL",
    "Excel",
    "Advanced Excel",
    "Power BI",
    "Tableau",
    "Statistics",
    "Pandas",
    "NumPy",
    "Machine Learning",
    "Data Analysis",
    "Data Visualization",
    "Communication",
    "MySQL",
    "PostgreSQL",
    "AWS",
    "Azure",
    "Java",
    "JavaScript",
    "HTML",
    "CSS",
    "React",
    "Django",
    "FastAPI",
    "PowerPoint",
    "R",
    "C++",
    "C#",
    "TensorFlow",
    "PyTorch",
    "MongoDB",
    "Git"
]


def extract_skills(text):

    if not text:
        return []

    found = []

    for skill in SKILL_KEYWORDS:

        pattern = (
            r"(?<![a-zA-Z0-9])"
            + re.escape(skill)
            + r"(?![a-zA-Z0-9])"
        )

        if re.search(pattern, text, re.IGNORECASE):
            found.append(skill)

    return found


def search_jooble_jobs(keyword, location):

    if not JOOBLE_API_KEY:
        raise ValueError(
            "JOOBLE_API_KEY missing. Check Render Environment Variables."
        )

    payload = {
        "keywords": keyword,
        "location": location
    }

    try:

        response = requests.post(
            JOOBLE_URL,
            json=payload,
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        raw_jobs = data.get("jobs", [])

        print("JOOBLE TOTAL:", data.get("totalCount"))
        print("JOOBLE RECEIVED:", len(raw_jobs))

        if raw_jobs:
            print("JOOBLE FIRST JOB FIELDS:", list(raw_jobs[0].keys()))
            print("JOOBLE FIRST JOB:", raw_jobs[0])

        jobs = []

        for index, job in enumerate(raw_jobs, start=1):

            title = job.get("title") or "Not specified"
            company = job.get("company") or "Not specified"
            job_location = job.get("location") or location

            # Jooble commonly provides description in snippet.
            description = (
                job.get("snippet")
                or job.get("description")
                or ""
            )

            description = str(description)

            # Extract skills from available text only.
            searchable_text = title + " " + description
            skills = extract_skills(searchable_text)

            salary = job.get("salary") or ""

            # Normalize job record for frontend.
            jobs.append({
                "id": index,
                "title": title,
                "company": company,
                "location": job_location,
                "experience": "Not specified",
                "education": "Not specified",
                "skills": skills,
                "tools": [],
                "salary": salary,
                "mode": "Not specified",
                "description": description,
                "link": job.get("link") or ""
            })

        print("PROCESSED JOBS:", len(jobs))
        print(
            "JOBS WITH DESCRIPTION:",
            sum(bool(j["description"]) for j in jobs)
        )
        print(
            "JOBS WITH SKILLS:",
            sum(bool(j["skills"]) for j in jobs)
        )

        return {
            "total_jobs": len(jobs),
            "jobs": jobs
        }

    except requests.exceptions.Timeout:
        raise ValueError("Jooble API request timed out.")

    except requests.exceptions.HTTPError as error:
        print("JOOBLE HTTP ERROR:", str(error))
        raise ValueError("Jooble API returned an HTTP error.")

    except requests.exceptions.RequestException as error:
        print("JOOBLE REQUEST ERROR:", str(error))
        raise ValueError("Unable to connect to Jooble API.")

    except (ValueError, TypeError, KeyError) as error:
        print("JOOBLE DATA ERROR:", str(error))
        raise
