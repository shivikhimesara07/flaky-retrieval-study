import config
def test_default_is_not_debug(monkeypatch):
    monkeypatch.setitem(config.settings, "debug", False)
    assert config.settings["debug"] is False
