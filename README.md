# BOUNTY‑BROKER

*... existing content omitted for brevity ...*

## Playground Gallery Edge‑Case Tests

A helper script ``tools/generate_playground_gallery_tests.py`` creates a suite of
parameterised pytest cases that exercise the gallery JSON endpoint with a range
of malformed and extreme inputs.  Run the generator and then execute the tests
with:

```bash
python3 -m pytest tests/generated
```

The generated file lives under ``tests/generated/test_playground_gallery_edge_cases.py``
and is automatically included in the CI workflow.
