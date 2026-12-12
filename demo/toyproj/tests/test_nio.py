import config
def test_nio():
    assert "x" not in config.settings
    config.settings["x"] = 1
