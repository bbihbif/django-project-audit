from pathlib import Path

from fastapi.responses import HTMLResponse


UI_DIR = Path(__file__).resolve().parent / 'ui'


def index_page() -> HTMLResponse:
    return HTMLResponse((UI_DIR / 'index.html').read_text(encoding='utf-8'))
