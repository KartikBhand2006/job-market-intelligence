
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.database import get_db_connection
from app.jooble import search_jooble_jobs


# ================= CONFIGURATION =================

app = FastAPI(
    title="Job Market Intelligence API",
    description="India Job Market Intelligence Backend",
    version="2.0.0"
)


# ================= CORS =================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5500",
        "http://localhost:5500",
        "https://kartikbhand2006.github.io",
        "null"
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ================= MODELS =================

class Job(BaseModel):
    job_title: str
    company: str
    location: str
    skills: str = ""
    salary: str = ""
    experience: str = ""


# ================= DATABASE HELPER =================

def get_connection():
    connection = get_db_connection()

    if connection is None:
        raise HTTPException(
            status_code=500,
            detail="Database connection failed"
        )

    return connection


# ================= HOME =================

@app.get("/")
def home():
    return {
        "success": True,
        "message": "Job Market Intelligence Backend is running",
        "version": "2.0.0"
    }


# ================= HEALTH =================

@app.get("/health")
def health():
    return {"status": "ok"}


# ================= DATABASE TEST =================

@app.get("/db-test")
def db_test():
    connection = get_connection()

    try:
        cursor = connection.cursor()
        cursor.execute("SELECT 1")

        return {
            "database": "Connected Successfully"
        }

    finally:
        cursor.close()
        connection.close()


# ================= ADD JOB =================

@app.post("/jobs")
def add_job(job: Job):

    connection = get_connection()
    cursor = connection.cursor()

    try:
        query = """
        INSERT INTO jobs
        (
            job_title,
            company,
            location,
            skills,
            salary,
            experience
        )
        VALUES (%s, %s, %s, %s, %s, %s)
        """

        values = (
            job.job_title,
            job.company,
            job.location,
            job.skills,
            job.salary,
            job.experience
        )

        cursor.execute(query, values)
        connection.commit()

        return {
            "success": True,
            "message": "Job added successfully"
        }

    except Exception:
        connection.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to add job"
        )

    finally:
        cursor.close()
        connection.close()


# ================= GET JOBS =================

@app.get("/jobs")
def get_jobs():

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM jobs")
        jobs = cursor.fetchall()

        return {
            "total_jobs": len(jobs),
            "jobs": jobs
        }

    finally:
        cursor.close()
        connection.close()


# ================= JOB ANALYTICS =================

@app.get("/jobs/analytics")
def job_analytics():

    connection = get_connection()
    cursor = connection.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT COUNT(*) AS total_jobs FROM jobs"
        )
        total = cursor.fetchone()

        cursor.execute(
            """
            SELECT COUNT(DISTINCT company) AS total_companies
            FROM jobs
            """
        )
        companies = cursor.fetchone()

        cursor.execute(
            """
            SELECT location, COUNT(*) AS job_count
            FROM jobs
            GROUP BY location
            """
        )
        locations = cursor.fetchall()

        return {
            "total_jobs": total["total_jobs"],
            "total_companies": companies["total_companies"],
            "jobs_by_location": locations
        }

    finally:
        cursor.close()
        connection.close()


# ================= JOOBLE LIVE JOBS =================

@app.get("/jooble/jobs")
def get_jooble_jobs(
    keyword: str = "Data Analyst",
    location: str = "India"
):

    try:
        result = search_jooble_jobs(keyword, location)

        raw_jobs = result.get("jobs", [])

        jobs = []

        for index, job in enumerate(raw_jobs):

            jobs.append({
                "id": index + 1,

                "title": job.get("title") or "Not specified",

                "company": job.get("company") or "Not specified",

                "location": job.get("location") or location,

                "experience": "Not specified",

                "education": "Not specified",

                "skills": [],

                "salary": 0,

                "mode": "Not specified",

                "description": job.get("snippet") or "",

                "link": job.get("link") or ""
            })

        return {
            "success": True,
            "total_jobs": len(jobs),
            "jobs": jobs
        }

    except Exception as e:

        print("JOOBLE ERROR:", str(e))

        raise HTTPException(
            status_code=502,
            detail="Jooble job search temporarily unavailable"
        )
