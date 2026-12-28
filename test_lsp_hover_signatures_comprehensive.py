import unittest
from lsp_hover_signatures import LSPServer, HoverRequest, get_hover_signature

class TestLspHoverSignaturesComprehensive(unittest.TestCase):
    def test_comprehensive_hover(self):
        server = LSPServer()
        req = HoverRequest("file:///test.lat", {"line": 1, "character": 5})
        res = server.handle_hover(req)
        self.assertIn("contents", res)

    def test_helper_functions(self):
        sig = get_hover_signature("x = 10", 0, 2)
        self.assertEqual(sig, "signature_info_at_0_2")

if __name__ == "__main__":
    unittest.main()
