import config
def test_tags_order():
    assert list(config.tags()) == ["alpha", "beta", "gamma", "delta"]
