import json
import os
from typing import Dict, Tuple, List

from jsonschema import Draft202012Validator, exceptions

# cache schema in memory
_schema_validator = None


def _load_schema() -> Draft202012Validator:
    """Load and compile the JSON schema for firing session."""
    global _schema_validator
    if _schema_validator is None:
        schema_path = os.path.join(
            os.path.dirname(__file__),
            "..",
            "schemas",
            "firing_session_schema.json"
        )
        with open(schema_path, "r", encoding="utf-8") as f:
            schema = json.load(f)
        _schema_validator = Draft202012Validator(schema)
    return _schema_validator


def validate_parameters(params: Dict) -> Tuple[bool, List[str]]:
    """
    Validate firing session parameters against schema.

    Args:
        params (dict): Session configuration data

    Returns:
        (valid, errors)
        - valid: bool
        - errors: list[str] of validation issues
    """
    validator = _load_schema()
    errors = [
        f"{err.path}: {err.message}" if err.path else err.message
        for err in validator.iter_errors(params)
    ]
    return len(errors) == 0, errors
