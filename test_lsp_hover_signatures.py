import unittest
from lsp_hover_signatures import TypeInferenceEngine, get_hover_signature

class TestLspHoverSignatures(unittest.TestCase):
    def test_type_inference_basic(self):
        engine = TypeInferenceEngine({"x": "int", "y": "str"})
        self.assertEqual(engine.infer_type("x"), "int")
        self.assertEqual(engine.infer_type("unknown"), "Any")

    def test_get_hover_signature(self):
        symbol_def = {"type": "Callable[[int], str]", "doc": "Converts int to str."}
        sig = get_hover_signature("convert_func", symbol_def)
        self.assertIn("convert_func: Callable[[int], str]", sig)
        self.assertIn("Converts int to str.", sig)

if __name__ == "__main__":
    unittest.main()
