from jsonschema import validate, ValidationError
from schema import DEPLOYMENT_CONFIG_SCHEMA


def validate_config(config: dict) -> tuple[bool, list[str]]:
    """
    Schema validation + business rules.
    Returns (is_valid, list_of_error_messages).
    """
    errors = []

    # Step 1: structural validation via JSON Schema
    try:
        validate(instance=config, schema=DEPLOYMENT_CONFIG_SCHEMA)
    except ValidationError as e:
        errors.append(f"Schema error: {e.message} (at field: {list(e.path) or 'root'})")
        return False, errors  # bail early — business rules assume valid structure

    # Step 2: cross-field business rules JSON Schema can't express
    replicas = config["replicas"]
    cpu_limit = config["resources"]["cpu_limit"]
    timeout = config["health_check"]["timeout_seconds"]
    interval = config["health_check"]["interval_seconds"]

    if replicas > 5 and cpu_limit < 1.0:
        errors.append(
            f"replicas={replicas} requires cpu_limit >= 1.0, got {cpu_limit}"
        )

    if timeout >= interval:
        errors.append(
            f"timeout_seconds ({timeout}) must be less than interval_seconds ({interval})"
        )

    if replicas > 10 and config["resources"]["memory_limit_mb"] < 512:
        errors.append(
            f"replicas={replicas} requires memory_limit_mb >= 512, got {config['resources']['memory_limit_mb']}"
        )

    return len(errors) == 0, errors
