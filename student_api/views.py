from pathlib import Path

from django.http import (
    FileResponse,
    Http404,
)


FRONTEND_DIR = (
    Path(__file__).resolve().parent.parent / "frontend"
)


def index(request):
    """Serve the SPA entry point at the site root."""
    index_file = FRONTEND_DIR / "index.html"

    if not index_file.is_file():
        raise Http404("Frontend index.html not found.")

    return FileResponse(open(index_file, "rb"))


def frontend_assets(request, path):
    """Serve CSS / JS / images from the frontend directory."""
    file_path = (FRONTEND_DIR / path).resolve()
    base = FRONTEND_DIR.resolve()

    if file_path != base and base not in file_path.parents:
        raise Http404("Invalid path.")

    if not file_path.is_file():
        raise Http404("File not found.")

    return FileResponse(open(file_path, "rb"))
