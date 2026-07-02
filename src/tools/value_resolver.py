def get_nested_value(data: dict, dotted_path: str):
    """
    Get a value from a nested dictionary using dot notation.

    Example:
    credentials.email
    config.browser.timeout
    """

    keys = dotted_path.split(".")
    current_value = data

    for key in keys:
        if not isinstance(current_value, dict) or key not in current_value:
            raise KeyError(f"Cannot resolve path: {dotted_path}")

        current_value = current_value[key]

    return current_value


def resolve_value(step: dict, context: dict, key: str = "value"):
    """
    Resolve a value from a workflow step.

    Supported:
    - direct value: {"value": "hello"}
    - dynamic value: {"value_from": "credentials.email"}
    - custom key: expected_text, expected_url, file_path, etc.
    """

    from_key = f"{key}_from"

    if from_key in step:
        return get_nested_value(context, step[from_key])

    if key in step:
        return step[key]

    if "value_from" in step:
        return get_nested_value(context, step["value_from"])

    if "value" in step:
        return step["value"]

    return None