from app.service.recovery_service import digest
def test_token_digest():
    assert len(digest("example"))==64
    assert digest("example")!=digest("other")
