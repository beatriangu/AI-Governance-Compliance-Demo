"""Counts derived from published report records."""


def examined_counts(evaluation) -> tuple[int, int]:
    obligations = evaluation.result.obligations
    return len(obligations), sum(item.applicability in {"yes", "no"} for item in obligations)
