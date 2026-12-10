
from app.jooble import search_jooble_jobs

try:
    result = search_jooble_jobs("Python Developer", "Pune")

    print("Jooble API Connected Successfully!")
    print("Total jobs:", result.get("totalCount"))
    print("First job:", result.get("jobs", [])[:1])

except Exception as e:
    print("Jooble API Error:", e)
