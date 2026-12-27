"""Secure utility functions for input sanitization."""

import html

def sanitize_input(text):
    if not isinstance(text, str):
        return ""
    return html.escape(text)
