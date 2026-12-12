import config
def test_nio(monkeypatch):
    assert "x" not in config.settings
    monkeypatch.setitem(config.settings, "x", 1)
