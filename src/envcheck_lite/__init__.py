"""Zero-dependency typed environment variable validation for Python."""

from .core import EnvSchema, EnvValidationError, load_dotenv

__all__ = ["EnvSchema", "EnvValidationError", "load_dotenv"]
__version__ = "0.1.0"
