def test_import():
    import edinvest  # noqa: F401


def test_version():
    import edinvest

    assert edinvest.__version__ == "0.1.0"
