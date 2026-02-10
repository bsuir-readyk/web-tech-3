import os
import uuid

from fastapi import APIRouter, Request, UploadFile, File
from fastapi.responses import HTMLResponse, RedirectResponse
from PIL import Image

router = APIRouter(tags=["thumbnails"])

UPLOAD_DIR = "uploads"
THUMB_DIR = "thumbnails"
THUMB_SIZE = (200, 200)
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"}


@router.get("/thumbnails", response_class=HTMLResponse)
async def thumbnails_page(request: Request, msg: str = ""):
    alert = ""
    if msg == "uploaded":
        alert = '<div class="alert alert-success">Image uploaded and thumbnail generated successfully!</div>'
    elif msg == "error":
        alert = '<div class="alert alert-error">Failed to upload image. Please try again.</div>'
    elif msg == "invalid":
        alert = '<div class="alert alert-error">Invalid file type. Allowed: JPG, PNG, GIF, BMP, WEBP.</div>'

    uploads = []
    if os.path.isdir(UPLOAD_DIR):
        for fname in sorted(os.listdir(UPLOAD_DIR), reverse=True):
            ext = os.path.splitext(fname)[1].lower()
            if ext in ALLOWED_EXTENSIONS:
                thumb_path = os.path.join(THUMB_DIR, f"thumb_{fname}")
                has_thumb = os.path.exists(thumb_path)
                uploads.append({
                    "filename": fname,
                    "upload_url": f"/uploads/{fname}",
                    "thumb_url": f"/thumbnails/thumb_{fname}" if has_thumb else None,
                })

    gallery_html = ""
    if uploads:
        gallery_html = '<div class="gallery">'
        for img in uploads:
            thumb_src = img["thumb_url"] if img["thumb_url"] else img["upload_url"]
            gallery_html += f"""
                <div class="gallery-item">
                    <a href="{img['upload_url']}" target="_blank">
                        <img src="{thumb_src}" alt="{img['filename']}">
                    </a>
                    <div class="info">{img['filename']}</div>
                </div>
            """
        gallery_html += "</div>"
    else:
        gallery_html = '<p style="color:#64748b;">No images uploaded yet.</p>'

    content = f"""
    {alert}
    <div class="card">
        <h2>Upload Image</h2>
        <form method="POST" action="/upload" enctype="multipart/form-data">
            <label>Select Image</label>
            <input type="file" name="file" accept="image/*" required>
            <button type="submit">Upload &amp; Generate Thumbnail</button>
        </form>
    </div>
    <div class="card">
        <h2>Gallery ({len(uploads)} images)</h2>
        {gallery_html}
    </div>
    """

    from main import page_template
    return page_template("Image Thumbnails", content)


@router.post("/upload", response_class=HTMLResponse)
async def upload_image(file: UploadFile = File(...)):
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in ALLOWED_EXTENSIONS:
        return RedirectResponse("/thumbnails?msg=invalid", status_code=303)

    try:
        unique_name = f"{uuid.uuid4().hex[:8]}_{file.filename}"
        upload_path = os.path.join(UPLOAD_DIR, unique_name)
        thumb_path = os.path.join(THUMB_DIR, f"thumb_{unique_name}")

        contents = await file.read()
        with open(upload_path, "wb") as f:
            f.write(contents)

        img = Image.open(upload_path)
        img.thumbnail(THUMB_SIZE)
        img.save(thumb_path)

        return RedirectResponse("/thumbnails?msg=uploaded", status_code=303)
    except Exception as e:
        print(f"Upload error: {e}")
        return RedirectResponse("/thumbnails?msg=error", status_code=303)
