import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

from fastapi import APIRouter, Request, Form
from fastapi.responses import HTMLResponse, RedirectResponse

router = APIRouter(tags=["email"])

_get_db = None


def init_email_db(get_db_func):
    global _get_db
    _get_db = get_db_func

    conn = get_db_func()
    try:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS recipients (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(255) NOT NULL,
                    email VARCHAR(255) NOT NULL UNIQUE
                )
            """)
            cur.execute("SELECT COUNT(*) AS cnt FROM recipients")
            if cur.fetchone()["cnt"] == 0:
                sample = [
                    ("Alice Johnson", "alice@example.com"),
                    ("Bob Smith", "bob@example.com"),
                    ("Carol Williams", "carol@example.com"),
                    ("Dave Brown", "dave@example.com"),
                    ("Eve Davis", "eve@example.com"),
                ]
                cur.executemany(
                    "INSERT INTO recipients (name, email) VALUES (%s, %s)", sample
                )
            conn.commit()
    finally:
        conn.close()


def _get_recipients():
    conn = _get_db()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, name, email FROM recipients ORDER BY name")
            return cur.fetchall()
    finally:
        conn.close()


def render_email_page(request: Request, msg: str = "") -> str:
    recipients = _get_recipients()

    alert = ""
    if msg == "sent":
        alert = '<div class="alert alert-success">Email sent successfully! Check <a href="http://localhost:8025" target="_blank">MailHog</a> to view it.</div>'
    elif msg == "error":
        alert = '<div class="alert alert-error">Failed to send email. Please try again.</div>'
    elif msg == "no_recipients":
        alert = '<div class="alert alert-error">Please select at least one recipient.</div>'

    checkboxes = ""
    for r in recipients:
        checkboxes += f"""
            <label>
                <input type="checkbox" name="recipients" value="{r['id']}">
                {r['name']} &lt;{r['email']}&gt;
            </label>
        """

    content = f"""
    {alert}
    <div class="card">
        <h2>Compose Email</h2>
        <form method="POST" action="/send">
            <label>Recipients</label>
            <div class="checkbox-group">
                {checkboxes}
            </div>
            <label>Subject</label>
            <input type="text" name="subject" required placeholder="Email subject...">
            <label>Message</label>
            <textarea name="body" required placeholder="Write your message here..."></textarea>
            <button type="submit">Send Email</button>
        </form>
    </div>
    <div class="card">
        <h2>All Recipients</h2>
        <table>
            <thead><tr><th>Name</th><th>Email</th></tr></thead>
            <tbody>
    """
    for r in recipients:
        content += f"<tr><td>{r['name']}</td><td>{r['email']}</td></tr>"

    content += """
            </tbody>
        </table>
    </div>
    <div class="card">
        <h2>Add Recipient</h2>
        <form method="POST" action="/add-recipient">
            <div class="row">
                <div>
                    <label>Name</label>
                    <input type="text" name="name" required placeholder="Full name">
                </div>
                <div>
                    <label>Email</label>
                    <input type="email" name="email" required placeholder="email@example.com">
                </div>
            </div>
            <button type="submit">Add Recipient</button>
        </form>
    </div>
    """

    from main import page_template
    return page_template("Email Sender", content)


@router.post("/send", response_class=HTMLResponse)
async def send_email(
    request: Request,
    subject: str = Form(""),
    body: str = Form(""),
):
    form = await request.form()
    recipient_ids = form.getlist("recipients")

    if not recipient_ids:
        return RedirectResponse("/?msg=no_recipients", status_code=303)

    conn = _get_db()
    try:
        with conn.cursor() as cur:
            placeholders = ",".join(["%s"] * len(recipient_ids))
            cur.execute(
                f"SELECT email FROM recipients WHERE id IN ({placeholders})",
                recipient_ids,
            )
            emails = [row["email"] for row in cur.fetchall()]
    finally:
        conn.close()

    if not emails:
        return RedirectResponse("/?msg=no_recipients", status_code=303)

    smtp_host = os.environ.get("SMTP_HOST", "localhost")
    smtp_port = int(os.environ.get("SMTP_PORT", "1025"))

    try:
        msg = MIMEMultipart()
        msg["From"] = "lab8@example.com"
        msg["To"] = ", ".join(emails)
        msg["Subject"] = subject
        msg.attach(MIMEText(body, "plain"))

        with smtplib.SMTP(smtp_host, smtp_port) as server:
            server.sendmail("lab8@example.com", emails, msg.as_string())

        return RedirectResponse("/?msg=sent", status_code=303)
    except Exception as e:
        print(f"Email error: {e}")
        return RedirectResponse("/?msg=error", status_code=303)


@router.post("/add-recipient", response_class=HTMLResponse)
async def add_recipient(
    name: str = Form(...),
    email: str = Form(...),
):
    conn = _get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT IGNORE INTO recipients (name, email) VALUES (%s, %s)",
                (name, email),
            )
        conn.commit()
    finally:
        conn.close()

    return RedirectResponse("/?msg=sent", status_code=303)
