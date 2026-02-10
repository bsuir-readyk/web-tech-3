"""FastAPI application with all task endpoints."""

from datetime import date

from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse

from task_01 import calculate_age
from task_02 import get_directory_size
from task_03 import EXAMPLE_STRUCTURE, flatten_unique
from task_04 import count_letters
from task_05 import get_mysql_version
from task_additional_01 import find_duplicates
from task_additional_02 import execute_select, result_to_html

app = FastAPI(title="Lab 5 - Standard Python Functions")


@app.get("/")
def root():
    return {
        "lab": "Lab 5 - Standard Python Functions",
        "endpoints": [
            "GET /task1?birthdate=1998-05-20",
            "GET /task2?path=/app",
            "GET /task3",
            "GET /task4?text=hello+world",
            "GET /task5",
            "GET /task_additional1?path=/app",
            "GET /task_additional2?query=SELECT+1",
        ],
    }


@app.get("/task1")
def task1(birthdate: date = Query(..., description="Birth date in YYYY-MM-DD format")):
    """Calculate person's age from birth date, precise to the day."""
    return calculate_age(birthdate)


@app.get("/task2")
def task2(path: str = Query("/app", description="Directory path to measure")):
    """Calculate total size of files in a directory."""
    return get_directory_size(path)


@app.get("/task3")
def task3():
    """Flatten a multidimensional structure and remove duplicates."""
    return flatten_unique(EXAMPLE_STRUCTURE)


@app.get("/task4")
def task4(text: str = Query(..., description="Text to analyze")):
    """Count frequency of each letter in text."""
    return count_letters(text)


@app.get("/task5")
def task5():
    """Connect to MySQL and get version."""
    return get_mysql_version()


@app.get("/task_additional1")
def task_additional1(path: str = Query("/app", description="Directory path to scan")):
    """Find duplicate files in a directory."""
    return find_duplicates(path)


@app.get("/task_additional2", response_class=HTMLResponse)
def task_additional2(query: str = Query("SELECT VERSION() AS version", description="SQL SELECT query")):
    """Execute a SELECT query and display result as HTML table."""
    result = execute_select(query)
    return result_to_html(result)
