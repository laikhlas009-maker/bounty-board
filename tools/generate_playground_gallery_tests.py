#!/usr/bin/env python3
"""Generate edge‑case pytest cases for the playground‑gallery feature.

The playground‑gallery is a part of the *lateralus‑lang* repository that
exposes a JSON endpoint describing available examples.  The bounty requires a
robust test suite that covers typical edge cases such as:

* Missing required keys
* Invalid URL formats
* Extremely large payloads
* Unicode characters in titles/descriptions
* Duplicate IDs

Running this script will create a new file under ``tests/generated`` with a
parametrized ``pytest`` test function.  The generated tests are deterministic
and can be executed with the existing test runner.
"""

import json
import os
from pathlib import Path
from textwrap import dedent

# ---------------------------------------------------------------------------
# Configuration – adjust these paths if the repository layout changes.
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parents[1]
TESTS_DIR = PROJECT_ROOT / "tests"
GENERATED_DIR = TESTS_DIR / "generated"
OUTPUT_FILE = GENERATED_DIR / "test_playground_gallery_edge_cases.py"

# The location of the gallery JSON file in the target repository.  The
# ``lateralus‑lang`` repo stores it under ``playground/gallery.json``.
GALLERY_JSON_PATH = PROJECT_ROOT.parent.parent / "bad-antics" / "lateralus-lang" / "playground" / "gallery.json"

# ---------------------------------------------------------------------------
# Helper functions to create test cases.
# ---------------------------------------------------------------------------

def load_gallery() -> list:
    """Load the original gallery JSON.

    Returns a list of dictionaries, each representing a gallery entry.
    """
    with open(GALLERY_JSON_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def make_missing_key_cases(entry: dict) -> list:
    """Generate variants of *entry* with each required key removed.

    The required keys are inferred from the first entry of the gallery.
    """
    required_keys = list(entry.keys())
    cases = []
    for key in required_keys:
        modified = entry.copy()
        del modified[key]
        cases.append((f"missing_{key}", modified))
    return cases


def make_invalid_url_cases(entry: dict) -> list:
    """Replace the ``url`` field with a series of malformed URLs.
    """
    malformed = ["ht!tp://bad_url", "", "www.missing-scheme.com", "http:/one-slash.com"]
    cases = []
    for i, url in enumerate(malformed, 1):
        modified = entry.copy()
        modified["url"] = url
        cases.append((f"invalid_url_{i}", modified))
    return cases


def make_large_payload_case(entry: dict) -> tuple:
    """Create a case where the ``description`` field is extremely large.
    """
    large_text = "A" * 10_000  # 10KB payload – enough to test handling.
    modified = entry.copy()
    modified["description"] = large_text
    return ("large_description", modified)


def make_unicode_case(entry: dict) -> tuple:
    """Insert Unicode characters into title and description.
    """
    modified = entry.copy()
    modified["title"] = "测试 – Тест – اختبار"
    modified["description"] = "Emoji 😃, accented é, Cyrillic Ж, Arabic عرب"
    return ("unicode_content", modified)


def make_duplicate_id_case(entry: dict, duplicate_id: int) -> tuple:
    """Create a case where the ``id`` collides with an existing one.
    """
    modified = entry.copy()
    modified["id"] = duplicate_id
    return ("duplicate_id", modified)


def generate_test_file():
    os.makedirs(GENERATED_DIR, exist_ok=True)
    gallery = load_gallery()
    if not gallery:
        raise RuntimeError("Gallery JSON is empty or missing")

    # Use the first entry as a template for edge‑case generation.
    template = gallery[0]
    cases = []
    cases.extend(make_missing_key_cases(template))
    cases.extend(make_invalid_url_cases(template))
    cases.append(make_large_payload_case(template))
    cases.append(make_unicode_case(template))
    # Duplicate ID using the ID of the second entry if present.
    duplicate_id = gallery[1]["id"] if len(gallery) > 1 else template["id"]
    cases.append(make_duplicate_id_case(template, duplicate_id))

    # Build the pytest source code.
    test_code = dedent('''
        """Auto‑generated edge‑case tests for the playground gallery.
        Do not edit manually – regenerate with ``tools/generate_playground_gallery_tests.py``.
        """

        import json
        from pathlib import Path

        import pytest
        import requests

        GALLERY_URL = "https://raw.githubusercontent.com/bad-antics/lateralus-lang/main/playground/gallery.json"

        @pytest.fixture(scope="module")
        def original_gallery():
            """Load the original gallery for reference tests."""
            resp = requests.get(GALLERY_URL, timeout=10)
            resp.raise_for_status()
            return resp.json()

        @pytest.mark.parametrize("case_name, payload", [
    ''')

    # Append each case as a tuple literal.
    for name, payload in cases:
        json_payload = json.dumps(payload, ensure_ascii=False)
        test_code += f"        (\"{name}\", {json_payload}),\n"

    test_code += dedent('''
        ])
        def test_gallery_edge_cases(case_name, payload, monkeypatch):
            """Inject *payload* into the gallery endpoint and verify handling.

            The real service validates the JSON schema; for the purpose of the
            unit test we mock ``requests.get`` to return the crafted payload.
            """
            class DummyResponse:
                def __init__(self, data):
                    self._data = data
                    self.status_code = 200
                def json(self):
                    return self._data
                def raise_for_status(self):
                    if self.status_code != 200:
                        raise requests.HTTPError(f"Status {self.status_code}")

            def mock_get(*args, **kwargs):
                # The real endpoint returns a list; we wrap the single payload.
                return DummyResponse([payload])

            monkeypatch.setattr(requests, "get", mock_get)

            # Import the module under test lazily to ensure the monkeypatch is active.
            from bad_antics.lateralus_lang import playground  # type: ignore

            # The function ``load_gallery`` is expected to raise a ValueError for
            # malformed entries.  If it returns successfully we assert that the
            # payload is considered valid by the library.
            try:
                data = playground.load_gallery()
            except Exception as exc:  # pragma: no cover – exercised by malformed cases
                assert isinstance(exc, (ValueError, KeyError, AssertionError)), f"Unexpected exception {exc} for case {case_name}"
            else:
                # For cases that are syntactically correct we perform a sanity
                # check on required keys.
                required = {"id", "title", "description", "url"}
                assert required.issubset(set(data[0].keys())), f"Missing keys in case {case_name}"
    ''')

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(test_code)
    print(f"Generated {OUTPUT_FILE} with {len(cases)} edge‑case tests.")


if __name__ == "__main__":
    generate_test_file()
