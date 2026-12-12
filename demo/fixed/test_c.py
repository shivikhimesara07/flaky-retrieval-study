import config
def test_needs_debug_on(monkeypatch):
    monkeypatch.setitem(config.settings, "debug", True)
    assert config.settings["debug"] is True
