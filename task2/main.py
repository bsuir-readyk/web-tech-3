"""
Main FastAPI application for Lab 2 - Basic Python Operations.
Imports all task modules and exposes them as HTTP endpoints.
"""

from fastapi import FastAPI, Query, Request
from fastapi.responses import HTMLResponse

from task_01 import analyze_args, format_html as task01_html
from task_02 import generate_table_html
from task_03 import generate_html as task03_html
from task_04 import digit_sum, format_html as task04_html
from task_05 import find_longest, format_html as task05_html
from task_additional_01 import analyze_params, format_html as task_add01_html
from task_additional_02 import generate_gradient_table_html

app = FastAPI(title="Lab 2 - Basic Python Operations")


@app.get("/", response_class=HTMLResponse)
async def index():
    """Landing page with links to all tasks."""
    return """<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Lab 2 - Basic Python Operations</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; max-width: 800px; }
        h1 { color: #333; }
        a { color: #4a90d9; text-decoration: none; }
        a:hover { text-decoration: underline; }
        li { margin: 8px 0; font-size: 16px; }
        code { background: #f0f0f0; padding: 2px 6px; border-radius: 3px; }
    </style>
</head>
<body>
    <h1>Lab 2: Basic Python Operations</h1>
    <h2>Main Tasks</h2>
    <ul>
        <li><a href="/task01?args=123,hello,3.14,42,world">Task 01</a> — Type analysis <code>/task01?args=123,hello,3.14</code></li>
        <li><a href="/task02?rows=10">Task 02</a> — HTML table <code>/task02?rows=10</code></li>
        <li><a href="/task03">Task 03</a> — Nested structure</li>
        <li><a href="/task04?number=123456">Task 04</a> — Sum of digits <code>/task04?number=123456</code></li>
        <li><a href="/task05?words=hello,world,python,programming,hi">Task 05</a> — Longest word <code>/task05?words=hello,world,foo</code></li>
    </ul>
    <h2>Bonus Tasks</h2>
    <ul>
        <li><a href="/task-additional-01?a=123&b=hello&c=3.14&d=42">Task Additional 01</a> — GET param type analysis <code>/task-additional-01?a=123&b=hello</code></li>
        <li><a href="/task-additional-02?rows=20">Task Additional 02</a> — Gradient table <code>/task-additional-02?rows=20</code></li>
    </ul>
</body>
</html>"""


@app.get("/task01", response_class=HTMLResponse)
async def task01(args: str = Query(..., description="Comma-separated values to analyze")):
    """Task 01: Determine type for each argument."""
    values = [v.strip() for v in args.split(",") if v.strip()]
    if not values:
        return HTMLResponse(
            content="<h1>Error</h1><p>Provide at least one value: /task01?args=123,hello,3.14</p>",
            status_code=400,
        )
    results = analyze_args(values)
    return task01_html(results)


@app.get("/task02", response_class=HTMLResponse)
async def task02(rows: int = Query(..., description="Number of rows", ge=1)):
    """Task 02: Generate HTML table with N rows."""
    return generate_table_html(rows)


@app.get("/task03", response_class=HTMLResponse)
async def task03():
    """Task 03: Display nested structure with colors."""
    return task03_html()


@app.get("/task04", response_class=HTMLResponse)
async def task04(number: str = Query(..., description="Number to sum digits of")):
    """Task 04: Sum of digits in a number."""
    if not any(ch.isdigit() for ch in number):
        return HTMLResponse(
            content="<h1>Error</h1><p>Provide a valid number: /task04?number=123</p>",
            status_code=400,
        )
    total, digits = digit_sum(number)
    return task04_html(number, total, digits)


@app.get("/task05", response_class=HTMLResponse)
async def task05(words: str = Query(..., description="Comma-separated words")):
    """Task 05: Find longest word(s)."""
    word_list = [w.strip() for w in words.split(",") if w.strip()]
    if not word_list:
        return HTMLResponse(
            content="<h1>Error</h1><p>Provide at least one word: /task05?words=hello,world</p>",
            status_code=400,
        )
    max_len, longest = find_longest(word_list)
    return task05_html(word_list, max_len, longest)


@app.get("/task-additional-01", response_class=HTMLResponse)
async def task_additional_01(request: Request):
    """Task Additional 01: Analyze GET query params."""
    params = dict(request.query_params)
    if not params:
        return HTMLResponse(
            content="<h1>Error</h1><p>Provide query params: /task-additional-01?a=123&b=hello</p>",
            status_code=400,
        )
    results = analyze_params(params)
    return task_add01_html(results)


@app.get("/task-additional-02", response_class=HTMLResponse)
async def task_additional_02(rows: int = Query(..., description="Number of rows", ge=1)):
    """Task Additional 02: Generate gradient table with N rows."""
    return generate_gradient_table_html(rows)
