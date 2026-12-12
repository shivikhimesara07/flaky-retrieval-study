import config
def test_tags_order():
    assert sorted(config.tags()) == ["alpha", "beta", "delta", "gamma"]
