"""
Lab 3: Typical Python Operations — FastAPI web application.

Endpoints:
    GET  /task1              — Remove duplicate cities, sort alphabetically
    GET  /task2              — Text processing with uppercase and purple coloring
    POST /task3              — Merge two number sets
    GET  /task4              — Reverse word order
    GET  /task5              — Process a multidimensional array
    GET  /task_additional1   — Remove duplicates from multidimensional array
    POST /task_additional2   — Sort lines alphabetically
"""

from __future__ import annotations

from fastapi import FastAPI, Query, Request
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel

from task_01 import process_cities
from task_02 import process_text_html
from task_03 import merge_sets
from task_04 import reverse_words
from task_05 import SAMPLE_ARRAY, format_array_html, process_array
from task_additional_01 import SAMPLE_ARRAY as ADDITIONAL_SAMPLE_ARRAY
from task_additional_01 import remove_duplicates
from task_additional_02 import sort_lines

app = FastAPI(title="Lab 3 — Typical Python Operations")


# --- Index page ---


@app.get("/", response_class=HTMLResponse)
async def index() -> str:
    return """<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Lab 3</title>
<style>
  body { font-family: system-ui, sans-serif; max-width: 800px; margin: 40px auto; padding: 0 20px; }
  a { color: #2563eb; }
  li { margin: 8px 0; }
  code { background: #f1f5f9; padding: 2px 6px; border-radius: 4px; font-size: 0.9em; }
</style></head><body>
<h1>Lab 3 &mdash; Typical Python Operations</h1>
<ul>
  <li><a href="/task1?cities=Moscow,Paris,London,Moscow,Berlin,Paris">Task 1</a> &mdash;
      Remove duplicates & sort cities
      <code>GET /task1?cities=Moscow,Paris,London,Moscow</code></li>
  <li><a href="/task2?text=one+two+three+four+five+six+seven+eight+nine">Task 2</a> &mdash;
      Text processing (uppercase + purple)
      <code>GET /task2?text=some+text+here</code></li>
  <li>Task 3 &mdash; Merge two number sets
      <code>POST /task3</code> with JSON <code>{"set1": [...], "set2": [...]}</code></li>
  <li><a href="/task4?text=раз+два+три+четыре">Task 4</a> &mdash;
      Reverse word order
      <code>GET /task4?text=раз+два+три+четыре</code></li>
  <li><a href="/task5">Task 5</a> &mdash;
      Process multidimensional array
      <code>GET /task5</code></li>
  <li><a href="/task_additional1">Additional 1</a> &mdash;
      Remove duplicates from multidimensional array
      <code>GET /task_additional1</code></li>
  <li>Additional 2 &mdash; Sort lines alphabetically
      <code>POST /task_additional2</code> with text body</li>
</ul>
</body></html>"""


# --- Task 1 ---


@app.get("/task1")
async def task1(
    cities: str = Query(..., description="Comma-separated list of cities"),
) -> JSONResponse:
    city_list = [c.strip() for c in cities.split(",") if c.strip()]
    if not city_list:
        return JSONResponse(
            status_code=400,
            content={"error": "No cities provided"},
        )
    result = process_cities(city_list)
    return JSONResponse(content={
        "original": city_list,
        "result": result,
    })


# --- Task 2 ---


@app.get("/task2", response_class=HTMLResponse)
async def task2(
    text: str = Query(..., description="Text to process"),
) -> str:
    if not text.strip():
        return "<p>Error: empty text</p>"
    processed = process_text_html(text)
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Task 2</title>
<style>
  body {{ font-family: system-ui, sans-serif; max-width: 800px; margin: 40px auto; padding: 0 20px; }}
</style></head><body>
<h1>Task 2 &mdash; Text Processing</h1>
<h3>Original:</h3>
<p>{text}</p>
<h3>Processed (every 3rd word UPPERCASE, every 3rd letter
<span style="color: purple;">purple</span>):</h3>
<p style="font-size: 1.3em; line-height: 1.6;">{processed}</p>
<p><a href="/">Back</a></p>
</body></html>"""


# --- Task 3 ---


class MergeSetsRequest(BaseModel):
    set1: list[int | float]
    set2: list[int | float]


@app.post("/task3")
async def task3(body: MergeSetsRequest) -> JSONResponse:
    result = merge_sets(body.set1, body.set2)
    return JSONResponse(content={
        "set1": body.set1,
        "set2": body.set2,
        "result": result,
    })


# --- Task 4 ---


@app.get("/task4")
async def task4(
    text: str = Query(..., description="Text to reverse"),
) -> JSONResponse:
    if not text.strip():
        return JSONResponse(
            status_code=400,
            content={"error": "Empty text"},
        )
    result = reverse_words(text)
    return JSONResponse(content={
        "original": text,
        "result": result,
    })


# --- Task 5 ---


@app.get("/task5", response_class=HTMLResponse)
async def task5() -> str:
    result = process_array(SAMPLE_ARRAY)
    original_html = format_array_html(SAMPLE_ARRAY)
    result_html = format_array_html(result)
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Task 5</title>
<style>
  body {{ font-family: system-ui, sans-serif; max-width: 900px; margin: 40px auto; padding: 0 20px; }}
  pre {{ background: #f1f5f9; padding: 16px; border-radius: 8px; font-size: 0.95em;
         line-height: 1.5; overflow-x: auto; }}
</style></head><body>
<h1>Task 5 &mdash; Process Multidimensional Array</h1>
<p>Rules: integers &times;2, floats rounded to hundredths, strings UPPERCASED.</p>
<h3>Original:</h3>
<pre>{original_html}</pre>
<h3>Processed:</h3>
<pre>{result_html}</pre>
<p><a href="/">Back</a></p>
</body></html>"""


# --- Task Additional 1 ---


@app.get("/task_additional1", response_class=HTMLResponse)
async def task_additional1() -> str:
    result = remove_duplicates(ADDITIONAL_SAMPLE_ARRAY)

    def fmt(arr: list) -> str:
        lines = []
        for i, row in enumerate(arr):
            lines.append(f"  [{i}]: {row}")
        return "\n".join(lines)

    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>Additional Task 1</title>
<style>
  body {{ font-family: system-ui, sans-serif; max-width: 900px; margin: 40px auto; padding: 0 20px; }}
  pre {{ background: #f1f5f9; padding: 16px; border-radius: 8px; font-size: 0.95em; line-height: 1.5; }}
</style></head><body>
<h1>Additional Task 1 &mdash; Remove Duplicates</h1>
<h3>Original:</h3>
<pre>{fmt(ADDITIONAL_SAMPLE_ARRAY)}</pre>
<h3>After removing duplicates:</h3>
<pre>{fmt(result)}</pre>
<p><a href="/">Back</a></p>
</body></html>"""


# --- Task Additional 2 ---


@app.post("/task_additional2")
async def task_additional2(request: Request) -> JSONResponse:
    body = await request.body()
    text = body.decode("utf-8")
    if not text.strip():
        return JSONResponse(
            status_code=400,
            content={"error": "Empty text body"},
        )
    sorted_lines = sort_lines(text)
    return JSONResponse(content={
        "original_lines": [l for l in text.splitlines() if l.strip()],
        "sorted_lines": sorted_lines,
    })
