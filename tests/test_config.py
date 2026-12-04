from data_explorer_agents.utils.config import load_config

YAML = """\
ai: {host: 127.0.0.1, port: 8002, database_url: "http://127.0.0.1:8003/"}
backend: {host: 127.0.0.1, port: 8001, database_url: "http://127.0.0.1:8003"}
database: {host: 127.0.0.1, port: 8003, database_url: "http://127.0.0.1:8003"}
ui: {host: 127.0.0.1, port: 8000, database_url: "http://127.0.0.1:8003"}
"""


def write(tmp_path):
    path = tmp_path / "config.yaml"
    path.write_text(YAML)
    return path


def test_url_is_built_from_host_and_port(tmp_path):
    config = load_config(write(tmp_path))
    assert config.ai.url == "http://127.0.0.1:8002"
    assert config.ai.database_url == "http://127.0.0.1:8003"


def test_environment_overrides_yaml(tmp_path, monkeypatch):
    monkeypatch.setenv("DATA_EXPLORER_AI_HOST", "0.0.0.0")
    monkeypatch.setenv("DATA_EXPLORER_AI_PORT", "9002")
    monkeypatch.setenv("DATA_EXPLORER_AI_DATABASE_URL", "http://database:8003")
    config = load_config(write(tmp_path))
    assert (config.ai.host, config.ai.port) == ("0.0.0.0", 9002)
    assert config.ai.database_url == "http://database:8003"
    assert config.backend.host == "127.0.0.1"


def test_base_url_is_what_other_apps_call(tmp_path, monkeypatch):
    monkeypatch.setenv("DATA_EXPLORER_AI_HOST", "0.0.0.0")
    monkeypatch.setenv("DATA_EXPLORER_AI_BASE_URL", "http://ai:8002/")
    assert load_config(write(tmp_path)).ai.url == "http://ai:8002"
