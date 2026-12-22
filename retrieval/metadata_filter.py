def build_metadata_filter(
    loan_type: str | None = None,
    filters: dict[str, str | int | float | bool] | None = None,
) -> dict:
    metadata = dict(filters or {})
    if loan_type is not None:
        normalized_loan_type = loan_type.strip()
        if normalized_loan_type:
            metadata["loan_type"] = normalized_loan_type

    if not metadata:
        return {}
    if len(metadata) == 1:
        return metadata
    return {"$and": [{key: value} for key, value in metadata.items()]}