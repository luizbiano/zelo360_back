from app.core.security import password_hash
def test_password():
    h=password_hash.hash("temporary-password")
    assert password_hash.verify("temporary-password",h)
    assert not password_hash.verify("wrong",h)
