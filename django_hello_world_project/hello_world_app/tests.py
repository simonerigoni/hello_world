import os
import tempfile
from unittest import mock

from django.core.exceptions import ImproperlyConfigured
from django.test import SimpleTestCase

import django_hello_world_project.config as config
from django_hello_world_project.config import _env_bool, _env_list, _secret_key


class ConfigTests(SimpleTestCase):
    def test_config_constants(self):
        self.assertEqual(config.PROJECT_NAME, "django_hello_world")
        self.assertEqual(config.ENV, os.environ.get("ENV", "local"))
        self.assertIsInstance(config.DEBUG, bool)
        self.assertIsInstance(config.ALLOWED_HOSTS, list)

    def test_env_bool_uses_default_when_unset(self):
        self.assertTrue(_env_bool("DJANGO_DEBUG", default=True, environ={}))
        self.assertFalse(_env_bool("DJANGO_DEBUG", default=False, environ={}))

    def test_env_bool_parses_true_and_false_values(self):
        for raw in ("1", "true", "TRUE", "Yes", "on"):
            self.assertTrue(_env_bool("DJANGO_DEBUG", default=False, environ={"DJANGO_DEBUG": raw}))
        for raw in ("0", "false", "FALSE", "No", "off"):
            self.assertFalse(_env_bool("DJANGO_DEBUG", default=True, environ={"DJANGO_DEBUG": raw}))

    def test_env_bool_rejects_invalid_value(self):
        with self.assertRaisesMessage(ValueError, "DJANGO_DEBUG"):
            _env_bool("DJANGO_DEBUG", default=True, environ={"DJANGO_DEBUG": "maybe"})

    def test_env_list_splits_and_strips(self):
        self.assertEqual(
            _env_list(
                "DJANGO_ALLOWED_HOSTS",
                default=[],
                environ={"DJANGO_ALLOWED_HOSTS": "example.com, www.example.com ,"},
            ),
            ["example.com", "www.example.com"],
        )

    def test_env_list_uses_default_when_unset(self):
        self.assertEqual(
            _env_list("DJANGO_ALLOWED_HOSTS", default=["localhost"], environ={}), ["localhost"]
        )

    def test_secret_key_uses_environment_value(self):
        self.assertEqual(_secret_key(environ={"DJANGO_SECRET_KEY": "test-secret"}), "test-secret")

    def test_secret_key_required_when_missing_or_blank(self):
        with self.assertRaisesMessage(ImproperlyConfigured, "DJANGO_SECRET_KEY is required"):
            _secret_key(environ={})
        with self.assertRaisesMessage(ImproperlyConfigured, "DJANGO_SECRET_KEY is required"):
            _secret_key(environ={"DJANGO_SECRET_KEY": "  "})


class DotenvTests(SimpleTestCase):
    """Check .env loading against a temporary project folder instead of the real one."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        fake_file = os.path.join(self.tmp.name, "django_hello_world_project", "config.py")
        os.makedirs(os.path.dirname(fake_file))
        real_abspath = os.path.abspath

        # config.py finds .env relative to its own location, so point it at the temp folder.
        def fake_abspath(path):
            if path == config.__file__:
                return fake_file
            return real_abspath(path)

        patcher = mock.patch.object(config.os.path, "abspath", fake_abspath)
        patcher.start()
        self.addCleanup(patcher.stop)

    def write_env(self, text):
        with open(os.path.join(self.tmp.name, ".env"), "w") as f:
            f.write(text)

    def test_load_local_settings_from_dotenv(self):
        self.write_env("DJANGO_ALLOWED_HOSTS=from-file.example\n")
        with mock.patch.dict(os.environ):
            os.environ.pop("DJANGO_ALLOWED_HOSTS", None)
            config._load_local_settings()
            self.assertEqual(os.getenv("DJANGO_ALLOWED_HOSTS"), "from-file.example")

    def test_load_local_settings_does_not_override_existing_vars(self):
        self.write_env("DJANGO_DEBUG=true\n")
        with mock.patch.dict(os.environ, {"DJANGO_DEBUG": "false"}):
            config._load_local_settings()
            self.assertEqual(os.getenv("DJANGO_DEBUG"), "false")

    def test_load_local_settings_missing_file_raises(self):
        with self.assertRaisesMessage(Exception, "Error: .env was not found in the project folder"):
            config._load_local_settings()
