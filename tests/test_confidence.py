from flowjudge.infer.confidence import classify


def test_n5_all_present_is_insufficient():
    assert classify(5, 5) == "insufficient"


def test_n8_all_present_is_high():
    assert classify(8, 8) == "high"


def test_n10_nine_present_is_low():
    assert classify(9, 10) == "low"


def test_n10_one_present_is_optional():
    assert classify(1, 10) == "optional"
