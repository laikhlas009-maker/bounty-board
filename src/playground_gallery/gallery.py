"""Playground Gallery core module."""

class Gallery:
    def __init__(self):
        self.snippets = []

    def add_snippet(self, name: str, code: str):
        self.snippets.append({"name": name, "code": code})
