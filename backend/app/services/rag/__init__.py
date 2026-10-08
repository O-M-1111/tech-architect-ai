class _StubRagService:
    def is_ready(self) -> bool:
        return False
    def search(self, query, k=None):
        return []


service = _StubRagService()
