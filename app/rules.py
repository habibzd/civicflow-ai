import re

HEATING = re.compile(r"\b(heating|boiler|radiators?)\b")
FAILURE = re.compile(
    r"\b(stopped|broken|broke|failed|failure|not working|isn't working|"
    r"won't work|no heating|no heat|gone off|packed up|died)\b"
)
CHILDREN = re.compile(
    r"\b(child|children|kid|kids|baby|babies|toddlers?|infants?|newborns?)\b"
)


def heating_failure_with_young_children(text: str) -> bool:
    """True only if the text mentions heating, a failure AND young children.

    A simple keyword check: it can miss paraphrases and can be fooled by
    negation. For safety it prefers false positives to missed urgent cases.
    """
    normalised = text.lower().replace("\u2019", "'")
    return bool(
        HEATING.search(normalised)
        and FAILURE.search(normalised)
        and CHILDREN.search(normalised)
    )
