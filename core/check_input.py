def validate_input(rd_spend, administration, marketing_spend, state):
    errors = []

    # Helper function for numeric fields
    def validate_number(value, field_name):
        if value is None or value == "":
            errors.append(f"{field_name} is required")
        elif not isinstance(value, (int, float)):
            errors.append(f"{field_name} must be a number")
        elif value < 0:
            errors.append(f"{field_name} must be a non-negative number")

    # Validate numeric inputs
    validate_number(rd_spend, "R&D Spend")
    validate_number(administration, "Administration")
    validate_number(marketing_spend, "Marketing Spend")

    # Validate state
    if state is None or state == "":
        errors.append("State is required")
    elif not isinstance(state, str):
        errors.append("State must be a string")
    elif not state.strip():
        errors.append("State cannot be empty")

    return errors
