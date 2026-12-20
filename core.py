"""Compare decorative layer records with a planned sequence."""
from collections import Counter


def layers(value):
    if (
        not isinstance(value, list)
        or len(value) > 256
        or any(not isinstance(label, str) or not label.strip() for label in value)
    ):
        raise ValueError("a stack must be an array of up to 256 nonblank layer labels")
    return [label.strip() for label in value]


def same_order(plan, actual):
    """Compute the length of the longest common ordered subsequence."""
    lengths = [0] * (len(actual) + 1)
    for planned in plan:
        diagonal = 0
        for index, observed in enumerate(actual, 1):
            above = lengths[index]
            if planned == observed:
                lengths[index] = diagonal + 1
            else:
                lengths[index] = max(above, lengths[index - 1])
            diagonal = above
    return lengths[-1]


def analyze(data):
    plan = layers(data.get("plan"))
    entries = data.get("pieces")
    if not isinstance(entries, list) or not entries:
        raise ValueError("pieces must be a nonempty array")
    expected = Counter(plan)
    pieces = []
    names = set()
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("id"), str) or not entry["id"].strip():
            raise ValueError("each piece needs a nonblank id")
        name = entry["id"].strip()
        if name in names:
            raise ValueError(f"duplicate piece id {name}")
        names.add(name)
        actual = layers(entry.get("layers"))
        counts = Counter(actual)
        ordered = same_order(plan, actual)
        missing = expected - counts
        extra = counts - expected
        displaced = (expected & counts).total() - ordered
        pieces.append(dict(id=name, missing=dict(missing), extra=dict(extra), order_displaced=displaced,
                           exact=not missing and not extra and displaced == 0))
    return {"review_ids": [row["id"] for row in pieces if not row["exact"]], "plan": plan, "pieces": pieces}


def marked(counter):
    return ", ".join(f"{key} x{amount}" for key, amount in counter.items()) or "-"


def render(report):
    lines = ["Plan  " + " > ".join(report["plan"]), ""]
    for piece in report["pieces"]:
        state = "exact match" if piece["exact"] else f'{piece["order_displaced"]} displaced shared layers'
        lines.extend([
            f'{piece["id"]:<13} {state}',
            f'  absent: {marked(piece["missing"])}  |  extra: {marked(piece["extra"])}',
        ])
    lines.append(f'Review ids: {report["review_ids"]}')
    return "\n".join(lines)
