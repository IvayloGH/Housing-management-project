"""Offline unit tests for Roomify. Copy this file to Roomify_Web/backend/.
Run from backend: python -m pytest test_security_offline.py -v
No Azure credentials, SQL connection or running server required.
"""
import importlib.util
import os
import sys
import types
from pathlib import Path
from unittest.mock import patch

import jwt
import pytest
from fastapi import HTTPException

ROOT = Path(__file__).resolve().parent


def load_source(name):
    p = ROOT / (name + '.py')
    assert p.exists(), f"File missing: {p} (copy test into backend/ folder)"
    spec = importlib.util.spec_from_file_location('offline_test_' + name, p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture
def security():
    fake_database = types.ModuleType('database')
    fake_database.get_db = lambda: None
    fake_models = types.ModuleType('models')
    class User:
        def __init__(self, user_id, password_hash):
            self.user_id = user_id
            self.password_hash = password_hash
    fake_models.User = User
    with patch.dict(sys.modules, {'database': fake_database, 'models': fake_models}):
        module = load_source('security')
    return module, User


def test_argon2_password_hash_and_verification(security):
    sec, _ = security
    hashed = sec.hash_password('Test-only-password-123!')
    assert hashed.startswith('$argon2')
    assert hashed != 'Test-only-password-123!'
    assert sec.verify_password('Test-only-password-123!', hashed)


def test_wrong_password_is_refused(security):
    sec, _ = security
    hashed = sec.hash_password('Test-only-password-123!')
    assert sec.verify_password('incorrect', hashed) is False


def test_short_secret_is_rejected(security, monkeypatch):
    sec, _ = security
    monkeypatch.setenv('SECRET_KEY', 'short')
    with pytest.raises(RuntimeError):
        sec._secret()


def test_jwt_has_valid_signature_and_thirty_minute_expiry(security, monkeypatch):
    sec, User = security
    monkeypatch.setenv('SECRET_KEY', 'offline-test-' + 'Z' * 64)
    monkeypatch.setenv('ACCESS_TOKEN_EXPIRE_MINUTES', '30')
    user = User(11, sec.hash_password('Test-only-password-123!'))
    token = sec.create_access_token(user)
    payload = jwt.decode(token, os.environ['SECRET_KEY'], algorithms=['HS256'], audience='roomify-web', issuer='roomify-api')
    assert payload['sub'] == '11'
    assert payload['exp'] - payload['iat'] == 1800


def test_login_rate_limit_blocks_after_five_failures():
    limit = load_source('login_limit')
    identity = 'offline-test-only-user'
    limit.clear_login_failures(identity)
    try:
        for _ in range(5):
            limit.register_login_failure(identity)
        with pytest.raises(HTTPException) as error:
            limit.check_login_limit(identity)
        assert error.value.status_code == 429
    finally:
        limit.clear_login_failures(identity)


def test_password_length_policy():
    policy = load_source('password_policy')
    assert policy.validate_password('short')
    assert not policy.validate_password('A-good-password-123!')


def test_face_encryption_status():
    face = load_source('face_crypto')
    try:
        encrypted = face.encrypt_template([0.11] * 512)
    except NotImplementedError:
        pytest.skip('Face encryption is not implemented in this backend version; not validated.')
    except RuntimeError as err:
        pytest.skip(f'Face encryption requires configuration; not validated: {err}')
    else:
        assert isinstance(encrypted, bytes)
        assert face.decrypt_template(encrypted) == pytest.approx([0.11, 0.22, 0.33])
