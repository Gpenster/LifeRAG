import pytest
from pydantic import ValidationError

from app.core.config import PROJECT_ROOT, Settings


def test_development_environment():
    settings = Settings(
        _env_file=None,
        app_env="development",
    )

    assert settings.is_production is False


def test_production_environment():
    settings = Settings(
        _env_file=None,
        app_env="production",
    )

    assert settings.is_production is True


def test_invalid_environment():
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            app_env="unknown",
        )


@pytest.mark.parametrize("top_k", [0, -1, 51])
def test_invalid_top_k(top_k):
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            top_k=top_k,
        )


def test_environment_variable_override(monkeypatch):
    monkeypatch.setenv("TOP_K", "20")

    settings = Settings(_env_file=None)

    assert settings.top_k == 20


def test_relative_knowledge_base_path():
    settings = Settings(
        _env_file=None,
        knowledge_base_dir="GP_Knowledge_Base",
    )

    assert settings.knowledge_base_dir == PROJECT_ROOT / "GP_Knowledge_Base"


def test_api_key_is_masked():
    settings = Settings(
        _env_file=None,
        openai_api_key="example-test-secret",
    )

    assert "example-test-secret" not in repr(settings)


def test_absolute_chroma_path_is_preserved(tmp_path):
    absolute_path = tmp_path / "chroma"

    settings = Settings(
        _env_file=None,
        chroma_db_dir=absolute_path,
    )

    assert settings.chroma_db_dir == absolute_path
