from outsummer.parsing import find_id_number


def test_find_id_number_respects_patterns():
    texts = [
        "User id 99999999 is invalid",
        "Their ID is 620123456",
    ]
    assert find_id_number(texts) == "620123456"


def test_returns_none_when_missing():
    assert find_id_number(["No identifier provided"]) is None
