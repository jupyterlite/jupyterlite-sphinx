import subprocess
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest.mock import Mock, patch

from jupyterlite_sphinx.jupyterlite_sphinx import jupyterlite_build


class TestBuild(unittest.TestCase):
    def test_silenced_build_reports_original_failure(self):
        app = Mock(srcdir="docs", outdir="build")
        app.builder.format = "html"
        app.env.config.configure_mock(
            jupyterlite_dir="docs",
            jupyterlite_content_dir="_contents",
            jupyterlite_config=None,
            jupyterlite_overrides=None,
            jupyterlite_contents=None,
            jupyterlite_ignore_contents=None,
            jupyterlite_build_command_options=None,
            jupyterlite_silence=True,
        )
        failure = subprocess.CalledProcessError(
            2,
            ["jupyter", "lite", "build"],
            output=b"building site",
            stderr=b"bad path: \xff",
        )
        output = StringIO()
        with (
            patch("subprocess.run", side_effect=failure),
            redirect_stdout(output),
            self.assertRaises(subprocess.CalledProcessError) as caught,
        ):
            jupyterlite_build(app, None)

        self.assertIs(caught.exception, failure)
        self.assertIn("building site", output.getvalue())
        self.assertIn("bad path", output.getvalue())
