import config
def test_enable_debug():
    config.settings["debug"] = True
    assert config.settings["debug"]
