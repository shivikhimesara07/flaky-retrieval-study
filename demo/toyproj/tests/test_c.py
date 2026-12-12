import config
def test_needs_debug_on():
    assert config.settings["debug"] is True
