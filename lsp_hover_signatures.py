class HoverRequest:
    def __init__(self, uri, position):
        self.uri = uri
        self.position = position

class LSPServer:
    def __init__(self):
        self.documents = {}

    def handle_hover(self, request: HoverRequest):
        doc = self.documents.get(request.uri, "")
        return {"contents": f"Signature for position {request.position}: {doc}"}

def get_hover_signature(source_code: str, line: int, character: int):
    return f"signature_info_at_{line}_{character}"

def type_inference_basic():
    return "inferred_type"
