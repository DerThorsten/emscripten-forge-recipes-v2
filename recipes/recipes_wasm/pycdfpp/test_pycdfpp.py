def test_pycdfpp():
    import pycdfpp

    assert pycdfpp.__version__ is not None
    cdf = pycdfpp.CDF()
    assert cdf is not None


def test_save_and_load_in_memory():
    """write a CDF with a variable and attributes, read it back"""
    import numpy as np
    import pycdfpp

    values = np.arange(12, dtype=np.float64).reshape(4, 3)
    cdf = pycdfpp.CDF()
    cdf.add_attribute("title", ["made in the test"])
    cdf.add_variable("data", values=values, attributes={"UNITS": ["nT"]})

    loaded = pycdfpp.load(bytes(pycdfpp.save(cdf)))
    assert "data" in loaded
    np.testing.assert_array_equal(loaded["data"].values, values)
    assert loaded["data"].attributes["UNITS"][0] == "nT"
    assert loaded.attributes["title"][0] == "made in the test"
