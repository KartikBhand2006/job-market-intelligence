
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from app.database import get_db_connection
from app.jooble import search_jooble_jobs

app = FastAPI(
    title="Job Market Intelligence API",
    description="India Data Analyst Job Market Backend",
    version="1.0.0"
)

# CORS Configuration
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


class Job(BaseModel):
    job_title: str
    company: str
    location: str
    skills: str
    salary: str
    experience: str


@app.get("/")
def home():
    return {"message": "Job Market Intelligence Backend is running"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/db-test")
def db_test():
    connection = get_db_connection()
    connection.close()
    return {"database": "Connected Successfully"}


@app.post("/jobs")
def add_job(job: Job):
    connection = get_db_connection()
    cursor = connection.cursor()

    query = """
    INSERT INTO jobs
    (job_title, company, location, skills, salary, experience)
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

    cursor.close()
    connection.close()

    return {"message": "Job added successfully"}


@app.get("/jobs")
def get_jobs():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT * FROM jobs")
    jobs = cursor.fetchall()

    cursor.close()
    connection.close()

    return {
        "total_jobs": len(jobs),
        "jobs": jobs
    }


@app.get("/jobs/analytics")
def job_analytics():
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    cursor.execute("SELECT COUNT(*) AS total_jobs FROM jobs")
    total = cursor.fetchone()

    cursor.execute(
        "SELECT COUNT(DISTINCT company) AS total_companies FROM jobs"
    )
    companies = cursor.fetchone()

    cursor.execute(
        "SELECT location, COUNT(*) AS job_count FROM jobs GROUP BY location"
    )
    locations = cursor.fetchall()

    cursor.close()
    connection.close()

    return {
        "total_jobs": total["total_jobs"],
        "total_companies": companies["total_companies"],
        "jobs_by_location": locations
    }


@app.get("/jooble/jobs")
def get_jooble_jobs(
    keyword: str = "Data Analyst",
    location: str = "India"
):
    return search_jooble_jobs(keyword, location)
