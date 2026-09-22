from flowjudge.infer.fields import walk_fields


def test_nested_array():
    got = walk_fields({"items": [{"id": 1}]})
    assert got[("items",)] == "array"
    assert got[("items", "*", "id")] == "number"
