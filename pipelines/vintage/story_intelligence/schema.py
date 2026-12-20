"""Small dependency-free validator for the keywords used in the episode schema."""

import json
from pathlib import Path


SCHEMA_PATH = Path(__file__).resolve().parent / "episode.schema.json"


def validate_json_schema(value, schema=None):
    """Validate an instance against the supported JSON Schema subset in this package."""
    if schema is None:
        with SCHEMA_PATH.open(encoding="utf-8") as source:
            schema = json.load(source)
    errors = []
    _validate(value, schema, schema, "$", errors)
    return errors


def _validate(value, schema, root, path, errors):
    if "$ref" in schema:
        target = schema["$ref"]
        if not target.startswith("#/$defs/"):
            errors.append(f"{path}: unsupported schema reference {target!r}")
            return
        name = target.removeprefix("#/$defs/")
        definition = root.get("$defs", {}).get(name)
        if definition is None:
            errors.append(f"{path}: unresolved schema reference {target!r}")
            return
        _validate(value, definition, root, path, errors)
        return

    expected_type = schema.get("type")
    if expected_type and not _matches_type(value, expected_type):
        errors.append(f"{path}: expected {expected_type}")
        return
    if "const" in schema and not _same_json_value(value, schema["const"]):
        errors.append(f"{path}: must equal {schema['const']!r}")
    if "enum" in schema and not any(_same_json_value(value, item) for item in schema["enum"]):
        errors.append(f"{path}: must be one of {schema['enum']!r}")

    if isinstance(value, str):
        if len(value) < schema.get("minLength", 0):
            errors.append(f"{path}: must contain at least {schema['minLength']} characters")
    if isinstance(value, list):
        if len(value) < schema.get("minItems", 0):
            errors.append(f"{path}: must contain at least {schema['minItems']} items")
        if "maxItems" in schema and len(value) > schema["maxItems"]:
            errors.append(f"{path}: must contain at most {schema['maxItems']} items")
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for index, item in enumerate(value):
                _validate(item, item_schema, root, f"{path}[{index}]", errors)
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        if "minimum" in schema and value < schema["minimum"]:
            errors.append(f"{path}: must be at least {schema['minimum']}")
        if "maximum" in schema and value > schema["maximum"]:
            errors.append(f"{path}: must be at most {schema['maximum']}")
        if "exclusiveMinimum" in schema and value <= schema["exclusiveMinimum"]:
            errors.append(f"{path}: must be greater than {schema['exclusiveMinimum']}")

    if isinstance(value, dict):
        for field in schema.get("required", []):
            if field not in value:
                errors.append(f"{path}.{field}: required property is missing")
        properties = schema.get("properties", {})
        if schema.get("additionalProperties") is False:
            for field in value.keys() - properties.keys():
                errors.append(f"{path}.{field}: additional property is not allowed")
        for field, child_schema in properties.items():
            if field in value:
                _validate(value[field], child_schema, root, f"{path}.{field}", errors)


def _matches_type(value, expected):
    types = {
        "object": lambda item: isinstance(item, dict),
        "array": lambda item: isinstance(item, list),
        "string": lambda item: isinstance(item, str),
        "integer": lambda item: isinstance(item, int) and not isinstance(item, bool),
        "number": lambda item: isinstance(item, (int, float)) and not isinstance(item, bool),
        "boolean": lambda item: isinstance(item, bool),
        "null": lambda item: item is None,
    }
    if isinstance(expected, list):
        return any(_matches_type(value, name) for name in expected)
    return types[expected](value)


def _same_json_value(left, right):
    if isinstance(left, bool) != isinstance(right, bool):
        return False
    return left == right
