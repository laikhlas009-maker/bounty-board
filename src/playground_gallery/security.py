import html
import re

PATH_TRAVERSAL_RX = re.compile(r"\.\./|\.\.\\")

def sanitize_path(user_path: str) -> str:
    """Prevents directory traversal attacks in file paths."""
    if not user_path or PATH_TRAVERSAL_RX.search(user_path):
        raise ValueError("Invalid or unsafe path detected")
    return user_path

def escape_html(content: str) -> str:
    """Prevents XSS/HTML injection by safely escaping strings for rendering."""
    if not isinstance(content, str):
        content = str(content)
    return html.escape(content, quote=True)
