def rerank_loans(query: str, loans: list[dict]) -> list[dict]:
    if not query.strip() or not loans:
        return loans
    return sorted(
        loans,
        key=lambda loan: loan.get("score", 0.0),
        reverse=True,
    )