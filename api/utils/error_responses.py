from typing import Any

from fastapi import status

from exceptions.base import ERRORS, ErrorCode
from schemas.error import ErrorResponse

_SCHEMA_REFERENCE_PREFIX = "#/components/schemas/"
_FASTAPI_VALIDATION_SCHEMA_NAME = "HTTPValidationError"
_VALIDATION_LIST_LINE = "A parameter is missing, has the wrong type, or falls outside its allowed values. `detail` is a list identifying the invalid parameters."


def _get_error_response_description(
    status_code: int, error_codes: list[ErrorCode]
) -> str:
    lines = [
        f"`{error_code}`: {ERRORS[error_code].public_line}"
        for error_code in error_codes
    ]
    if status_code == status.HTTP_422_UNPROCESSABLE_CONTENT:
        lines.append(_VALIDATION_LIST_LINE)
    return "\n\n".join(lines)


def _get_error_response(
    status_code: int, error_codes: list[ErrorCode]
) -> dict[str, Any]:
    description = _get_error_response_description(status_code, error_codes)
    if status_code != status.HTTP_422_UNPROCESSABLE_CONTENT:
        return {"description": description}
    return {
        "description": description,
        "content": {
            "application/json": {
                "schema": {
                    "anyOf": [
                        {
                            "$ref": _SCHEMA_REFERENCE_PREFIX
                            + _FASTAPI_VALIDATION_SCHEMA_NAME
                        },
                        {"$ref": _SCHEMA_REFERENCE_PREFIX + ErrorResponse.__name__},
                    ]
                }
            }
        },
    }


def get_error_component_schemas() -> dict[str, Any]:
    error_response_schema = ErrorResponse.model_json_schema(
        ref_template=_SCHEMA_REFERENCE_PREFIX + "{model}"
    )
    return {
        **error_response_schema.pop("$defs"),
        ErrorResponse.__name__: error_response_schema,
    }


def get_error_responses(*error_codes: ErrorCode) -> dict[int | str, dict[str, Any]]:
    status_code_to_error_codes: dict[int, list[ErrorCode]] = {}
    for error_code in error_codes:
        status_code_to_error_codes.setdefault(
            ERRORS[error_code].status_code, []
        ).append(error_code)
    return {
        status_code: _get_error_response(status_code, status_code_error_codes)
        for status_code, status_code_error_codes in status_code_to_error_codes.items()
    }
