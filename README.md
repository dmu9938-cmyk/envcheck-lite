# envcheck-lite

Zero-dependency typed environment variable validation for Python applications and CLI tools. Fail fast at startup with clear, aggregated error messages instead of cryptic runtime crashes.

## Installation

```bash
pip install envcheck-lite
```

## Quickstart

```python
from envcheck_lite import EnvSchema, load_dotenv

load_dotenv()

config = (
    EnvSchema()
    .require_url("DATABASE_URL", schemes=("postgres", "postgresql"))
    .require_int("PORT", min_val=1, max_val=65535)
    .optional_bool("DEBUG", default=False)
    .require_str("APP_ENV", choices=["development", "staging", "production"])
    .validate()
)

print(config["PORT"])  # Typed as int
```

## Roadmap

See the pinned [Roadmap issue](https://github.com/dmu9938-cmyk/envcheck-lite/issues) for upcoming features (`float` support, dataclass mapping, and CLI check mode).

## Contributing & Security

- Read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a Pull Request.
- Report vulnerabilities privately following [SECURITY.md](SECURITY.md).
