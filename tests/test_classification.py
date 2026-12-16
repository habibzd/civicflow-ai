import pytest

from app.classification import ClassificationError, parse_classification


def test_valid_output_is_accepted():
    result = parse_classification('{"category": "waste", "priority": "routine"}')
    assert result.category == "waste"
    assert result.priority == "routine"


@pytest.mark.parametrize(
    "raw",
    [
        "not json at all",
        "",
        "null",
        "[]",
        '{"category": "waste"}',
        '{"priority": "routine"}',
        '{"category": "waste", "priority": "routine", "send_reply": true}',
        '{"category": "parks", "priority": "routine"}',
        '{"category": "waste", "priority": "high"}',
        '{"category": 5, "priority": "routine"}',
        '{"category": "waste", "priority": null}',
        '```json\n{"category": "waste", "priority": "routine"}\n```',
    ],
)
def test_unusable_output_is_rejected(raw):
    with pytest.raises(ClassificationError):
        parse_classification(raw)
