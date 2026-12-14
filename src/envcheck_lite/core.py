from __future__ import annotations

import os
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


class EnvValidationError(ValueError):
    """Raised when one or more environment variables fail validation."""

    def __init__(self, errors: list[str]) -> None:
        self.errors = errors
        message = "Environment validation failed:\n" + "\n".join(
            f"  - {err}" for err in errors
        )
        super().__init__(message)


def load_dotenv(path: str | Path = ".env", *, override: bool = False) -> dict[str, str]:
    """Load KEY=VALUE pairs from a .env file into os.environ without external dependencies."""
    file_path = Path(path)
    loaded: dict[str, str] = {}
    if not file_path.is_file():
        return loaded

    for raw_line in file_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        loaded[key] = value
        if override or key not in os.environ:
            os.environ[key] = value

    return loaded


class EnvSchema:
    """Declarative schema for validating and casting environment variables at startup."""

    _TRUE_VALUES = {"1", "true", "yes", "on"}
    _FALSE_VALUES = {"0", "false", "no", "off"}

    def __init__(self, environ: Mapping[str, str] | None = None) -> None:
        self._environ = environ if environ is not None else os.environ
        self._rules: list[tuple[str, str, bool, Any, dict[str, Any]]] = []

    def require_str(
        self, name: str, *, choices: Sequence[str] | None = None
    ) -> EnvSchema:
        self._rules.append((name, "str", True, None, {"choices": choices}))
        return self

    def optional_str(
        self,
        name: str,
        default: str | None = None,
        *,
        choices: Sequence[str] | None = None,
    ) -> EnvSchema:
        self._rules.append((name, "str", False, default, {"choices": choices}))
        return self

    def require_int(
        self,
        name: str,
        *,
        min_val: int | None = None,
        max_val: int | None = None,
    ) -> EnvSchema:
        self._rules.append(
            (name, "int", True, None, {"min_val": min_val, "max_val": max_val})
        )
        return self

    def optional_int(
        self,
        name: str,
        default: int | None = None,
        *,
        min_val: int | None = None,
        max_val: int | None = None,
    ) -> EnvSchema:
        self._rules.append(
            (name, "int", False, default, {"min_val": min_val, "max_val": max_val})
        )
        return self

    def require_bool(self, name: str) -> EnvSchema:
        self._rules.append((name, "bool", True, None, {}))
        return self

    def optional_bool(self, name: str, default: bool = False) -> EnvSchema:
        self._rules.append((name, "bool", False, default, {}))
        return self

    def require_url(
        self, name: str, *, schemes: Sequence[str] = ("http", "https")
    ) -> EnvSchema:
        self._rules.append((name, "url", True, None, {"schemes": tuple(schemes)}))
        return self

    def validate(self) -> dict[str, Any]:
        """Validate all configured variables and return a typed dictionary."""
        result: dict[str, Any] = {}
        errors: list[str] = []

        for name, kind, required, default, opts in self._rules:
            raw = self._environ.get(name)
            if raw is None or raw.strip() == "":
                if required:
                    errors.append(f"{name}: missing required variable")
                else:
                    result[name] = default
                continue

            value = raw.strip()

            if kind == "str":
                choices = opts.get("choices")
                if choices is not None and value not in choices:
                    errors.append(
                        f"{name}: expected one of {list(choices)}, got '{value}'"
                    )
                else:
                    result[name] = value

            elif kind == "int":
                try:
                    parsed_int = int(value)
                except ValueError:
                    errors.append(f"{name}: expected integer, got '{value}'")
                    continue
                min_val = opts.get("min_val")
                max_val = opts.get("max_val")
                if min_val is not None and parsed_int < min_val:
                    errors.append(f"{name}: must be >= {min_val}, got {parsed_int}")
                elif max_val is not None and parsed_int > max_val:
                    errors.append(f"{name}: must be <= {max_val}, got {parsed_int}")
                else:
                    result[name] = parsed_int

            elif kind == "bool":
                lowered = value.lower()
                if lowered in self._TRUE_VALUES:
                    result[name] = True
                elif lowered in self._FALSE_VALUES:
                    result[name] = False
                else:
                    errors.append(
                        f"{name}: expected boolean (true/false/1/0), got '{value}'"
                    )

            elif kind == "url":
                parsed_url = urlparse(value)
                allowed_schemes = opts["schemes"]
                if parsed_url.scheme not in allowed_schemes or not parsed_url.netloc:
                    errors.append(
                        f"{name}: expected valid URL with scheme {list(allowed_schemes)}, got '{value}'"
                    )
                else:
                    result[name] = value

        if errors:
            raise EnvValidationError(errors)

        return result
