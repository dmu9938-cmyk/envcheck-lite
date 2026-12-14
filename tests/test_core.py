import tempfile
import unittest
from pathlib import Path

from envcheck_lite import EnvSchema, EnvValidationError, load_dotenv


class TestEnvSchema(unittest.TestCase):
    def test_valid_schema(self) -> None:
        env = {
            "API_URL": "https://api.example.com",
            "PORT": "8080",
            "DEBUG": "true",
            "ENV": "production",
        }
        config = (
            EnvSchema(env)
            .require_url("API_URL")
            .require_int("PORT", min_val=1, max_val=65535)
            .require_bool("DEBUG")
            .require_str("ENV", choices=["development", "production"])
            .optional_int("WORKERS", default=4)
            .validate()
        )
        self.assertEqual(config["API_URL"], "https://api.example.com")
        self.assertEqual(config["PORT"], 8080)
        self.assertTrue(config["DEBUG"])
        self.assertEqual(config["ENV"], "production")
        self.assertEqual(config["WORKERS"], 4)

    def test_collects_multiple_errors(self) -> None:
        env = {"PORT": "not-a-number", "API_URL": "invalid-url"}
        schema = (
            EnvSchema(env)
            .require_str("SECRET_KEY")
            .require_int("PORT")
            .require_url("API_URL")
        )
        with self.assertRaises(EnvValidationError) as ctx:
            schema.validate()

        self.assertEqual(len(ctx.exception.errors), 3)

    def test_load_dotenv(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            env_file = Path(tmpdir) / ".env"
            env_file.write_text('# Comment\nFOO="bar"\nBAZ=123\n', encoding="utf-8")
            parsed = load_dotenv(env_file, override=True)
            self.assertEqual(parsed, {"FOO": "bar", "BAZ": "123"})


if __name__ == "__main__":
    unittest.main()
