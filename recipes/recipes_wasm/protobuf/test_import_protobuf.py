def test_import():
    from google.protobuf import descriptor as _descriptor


def test_implementation_is_upb():
    """the compiled extension is used, not the pure Python fallback"""
    from google.protobuf.internal import api_implementation

    assert api_implementation.Type() == "upb"


def test_roundtrip():
    """serialize and parse well-known types, binary and JSON"""
    from google.protobuf import json_format, struct_pb2, timestamp_pb2

    ts = timestamp_pb2.Timestamp(seconds=1798243200, nanos=5)
    parsed = timestamp_pb2.Timestamp.FromString(ts.SerializeToString())
    assert parsed == ts and parsed.seconds == 1798243200 and parsed.nanos == 5

    s = struct_pb2.Struct()
    s.update({"name": "x", "values": [1.5, 2.5], "nested": {"ok": True}})
    back = struct_pb2.Struct.FromString(s.SerializeToString())
    assert json_format.MessageToDict(back) == {
        "name": "x",
        "values": [1.5, 2.5],
        "nested": {"ok": True},
    }
    assert json_format.Parse(json_format.MessageToJson(s), struct_pb2.Struct()) == s


def test_int64_fields():
    """64-bit fields keep their value (wasm32 has 32-bit longs)"""
    from google.protobuf import wrappers_pb2

    for value in (2**40 + 3, -(2**62), 2**63 - 1):
        m = wrappers_pb2.Int64Value(value=value)
        assert wrappers_pb2.Int64Value.FromString(m.SerializeToString()).value == value
    m = wrappers_pb2.UInt64Value(value=2**64 - 1)
    assert wrappers_pb2.UInt64Value.FromString(m.SerializeToString()).value == 2**64 - 1
