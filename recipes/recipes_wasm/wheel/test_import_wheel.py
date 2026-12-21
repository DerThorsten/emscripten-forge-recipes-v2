def test_import():
    import wheel


def test_wheelfile_roundtrip(tmp_path):
    from wheel.wheelfile import WheelFile

    path = tmp_path / "demo-1.0-py3-none-any.whl"
    src = tmp_path / "hello.py"
    src.write_text("x = 1\n")
    with WheelFile(path, "w") as wf:
        wf.write(str(src), "hello.py")
    with WheelFile(path) as wf:
        assert "hello.py" in wf.namelist()
        assert wf.read("hello.py") == b"x = 1\n"
