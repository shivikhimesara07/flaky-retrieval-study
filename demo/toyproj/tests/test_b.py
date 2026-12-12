import config
def test_default_is_not_debug():
    assert config.settings["debug"] is False
