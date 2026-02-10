"""Main FastAPI application — Lab 4 OOP in Python.

Aggregates all task endpoints into a single web app.
"""

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse

from task_01 import FormBuilder
from task_02 import SafeFormBuilder
from task_03 import Logger
from task_04 import SmartDate
from task_05 import CryptoManager
from task_additional_01 import TableBuilder
from task_additional_02 import FileSystemObject

app = FastAPI(title="Lab 4 — OOP in Python")

STYLE = """
<style>
    body { font-family: sans-serif; max-width: 800px; margin: 40px auto; padding: 0 20px; }
    .form-field { margin: 12px 0; }
    label { display: inline-block; min-width: 100px; }
    .group-label { display: block; font-weight: bold; margin-bottom: 4px; }
    .radio-group { margin-left: 10px; }
    button { margin-top: 12px; padding: 8px 20px; }
    table { border-collapse: collapse; width: 100%; }
    th, td { text-align: left; padding: 8px; }
    th { background: #f0f0f0; }
    h1 { color: #333; }
    pre { background: #f5f5f5; padding: 16px; border-radius: 4px; overflow-x: auto; }
</style>
"""


def html_page(title: str, body: str) -> HTMLResponse:
    """Wrap body in a full HTML page."""
    return HTMLResponse(
        f"<!DOCTYPE html><html><head><meta charset='utf-8'>"
        f"<title>{title}</title>{STYLE}</head>"
        f"<body><h1>{title}</h1>{body}</body></html>"
    )


# ---------- Index ----------

@app.get("/", response_class=HTMLResponse)
async def index():
    links = [
        ("/task1", "Task 1 — FormBuilder"),
        ("/task2?someName=ABC&email=test@example.com&role=User", "Task 2 — SafeFormBuilder (with params)"),
        ("/task3?message=hello&output=screen", "Task 3 — Logger"),
        ("/task4?date=2024-03-15", "Task 4 — SmartDate"),
        ("/docs#/default/task5_endpoint_task5_post", "Task 5 — CryptoManager (POST, use /docs)"),
        ("/task_additional1", "Bonus 1 — TableBuilder"),
        ("/task_additional2", "Bonus 2 — FileSystemObject"),
    ]
    items = "".join(f'<li><a href="{href}">{text}</a></li>' for href, text in links)
    return html_page("Lab 4 — OOP in Python", f"<ul>{items}</ul>")


# ---------- Task 1: FormBuilder ----------

@app.get("/task1", response_class=HTMLResponse)
async def task1_endpoint():
    builder = FormBuilder(method="POST", action="/submit", submit_text="Send")
    builder.add_text_field("username", "guest")
    builder.add_text_field("email")
    builder.add_radio_group("role", ["Admin", "User", "Guest"])
    builder.add_radio_group("newsletter", ["Yes", "No"])
    return html_page("Task 1 — FormBuilder", builder.get_form())


# ---------- Task 2: SafeFormBuilder ----------

@app.get("/task2", response_class=HTMLResponse)
async def task2_endpoint(request: Request):
    params = dict(request.query_params)
    builder = SafeFormBuilder(
        method="GET",
        action="/task2",
        submit_text="Send",
        params=params,
    )
    builder.add_text_field("someName", "default")
    builder.add_text_field("email", "")
    builder.add_radio_group("role", ["Admin", "User", "Guest"])
    return html_page("Task 2 — SafeFormBuilder", builder.get_form())


# ---------- Task 3: Logger ----------

@app.get("/task3")
async def task3_endpoint(message: str = "Hello!", output: str = "screen"):
    logger = Logger(output=output, filename="logs/web.log" if output == "file" else None)
    formatted = logger.log(message)

    if output == "file":
        return JSONResponse({
            "status": "ok",
            "output": "file",
            "filename": "logs/web.log",
            "message": formatted,
        })
    return JSONResponse({
        "status": "ok",
        "output": "screen",
        "message": formatted,
    })


# ---------- Task 4: SmartDate ----------

@app.get("/task4")
async def task4_endpoint(date: str = "2024-03-15", unit: str = "days"):
    try:
        sd = SmartDate(date)
        return JSONResponse(sd.to_dict(unit))
    except ValueError as e:
        return JSONResponse({"error": str(e)}, status_code=400)


# ---------- Task 5: CryptoManager ----------

@app.post("/task5")
async def task5_endpoint(request: Request):
    body = await request.json()
    text = body.get("text", "")
    password = body.get("password", "")
    action = body.get("action", "encrypt")

    if not text or not password:
        return JSONResponse({"error": "Both 'text' and 'password' are required."}, status_code=400)

    try:
        cm = CryptoManager(algorithm="fernet", password=password)
        if action == "encrypt":
            result = cm.encrypt(text)
        elif action == "decrypt":
            result = cm.decrypt(text)
        else:
            return JSONResponse({"error": f"Unknown action '{action}'."}, status_code=400)

        return JSONResponse({"action": action, "input": text, "result": result})
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=400)


# ---------- Bonus Task 1: TableBuilder ----------

@app.get("/task_additional1", response_class=HTMLResponse)
async def task_additional1_endpoint():
    table = TableBuilder(headers=["#", "Name", "Role", "Status"])
    table.add_row(["1", "Alice", "Developer", "Active"])
    table.add_row(["2", "Bob", "Designer", "Active"])
    table.add_row(["3", "Charlie", "Manager", "On Leave"])
    table.add_row(["4", "Diana", "QA Engineer", "Active"])
    return html_page("Bonus 1 — TableBuilder", table.get_table())


# ---------- Bonus Task 2: FileSystemObject ----------

@app.get("/task_additional2")
async def task_additional2_endpoint(path: str = ".", unit: str = "KB"):
    objects = FileSystemObject.scan_directory(path)
    return JSONResponse({
        "path": path,
        "unit": unit,
        "files": [obj.to_dict(unit) for obj in objects],
    })
