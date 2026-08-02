"""Tests for tool creator sandbox modes.

Tests the restricted_imports guard by running code in actual subprocesses,
matching how tool_creator.py executes custom tools.
"""

import subprocess
import sys
import tempfile
import os
import pytest


# Pre-import allowed packages (same as tool_creator.py)
_PRE_IMPORTS = (
    "import math, datetime, collections, itertools, functools, decimal, statistics, re\n"
    "try:\n"
    "    import numpy, numpy as np\n"
    "except ImportError:\n"
    "    pass\n"
    "try:\n"
    "    import pandas, pandas as pd\n"
    "except ImportError:\n"
    "    pass\n"
    "\n"
)

# The import guard injected after pre-imports
_IMPORT_GUARD = (
    "import builtins as _builtins\n"
    "_ALLOWED = {'json', 'sys', 'math', 'datetime', 'time', 'numpy', 'np', 'pandas', 'pd', 'collections', 'itertools', 'functools', 'decimal', 'statistics', 're', 'builtins', 'numbers', 'operator', 'typing', 'types', 'abc', 'enum', 'warnings', 'contextlib', 'io', 'copy', 'struct', 'string', 'textwrap', 'bisect', 'heapq', 'array'}\n"
    "_original_import = _builtins.__import__\n"
    "def _restricted_import(name, *args, **kwargs):\n"
    "    top = name.split('.')[0]\n"
    "    if top not in _ALLOWED and not top.startswith('_'):\n"
    "        raise ImportError(f'Import of {name!r} is not allowed in restricted sandbox mode. Allowed: {sorted(_ALLOWED)}')\n"
    "    return _original_import(name, *args, **kwargs)\n"
    "_builtins.__import__ = _restricted_import\n"
    "\n"
)


def _run_code(code: str, with_guard: bool = True) -> tuple[int, str, str]:
    """Run code in a subprocess, optionally with the import guard."""
    if with_guard:
        full_code = f"import json, sys\n{_PRE_IMPORTS}{_IMPORT_GUARD}{code}"
    else:
        full_code = f"import json, sys\n{code}"

    with tempfile.NamedTemporaryFile(mode="w", suffix=".py", delete=False) as f:
        f.write(full_code)
        path = f.name

    try:
        result = subprocess.run(
            [sys.executable, path],
            capture_output=True,
            text=True,
            timeout=10,
        )
        return result.returncode, result.stdout, result.stderr
    finally:
        os.unlink(path)


class TestRestrictedImportsGuard:
    def test_allowed_import_math(self):
        code = "import math\nprint(math.sqrt(4))"
        rc, stdout, stderr = _run_code(code, with_guard=True)
        assert rc == 0
        assert "2.0" in stdout

    def test_allowed_import_json(self):
        code = "print(json.dumps({'a': 1}))"
        rc, stdout, stderr = _run_code(code, with_guard=True)
        assert rc == 0
        assert '"a"' in stdout

    def test_allowed_import_numpy(self):
        code = "import numpy as np\nprint(np.array([1,2,3]).sum())"
        rc, stdout, stderr = _run_code(code, with_guard=True)
        assert rc == 0
        assert "6" in stdout

    def test_allowed_import_datetime(self):
        code = "import datetime\nprint(datetime.date.today())"
        rc, stdout, stderr = _run_code(code, with_guard=True)
        assert rc == 0

    def test_allowed_import_pandas(self):
        code = "import pandas as pd\nprint(pd.DataFrame({'a': [1]}).shape)"
        rc, stdout, stderr = _run_code(code, with_guard=True)
        assert rc == 0

    def test_blocked_import_os(self):
        code = "import os\nprint(os.getcwd())"
        rc, stdout, stderr = _run_code(code, with_guard=True)
        assert rc != 0
        assert "not allowed" in stderr

    def test_blocked_import_subprocess(self):
        code = "import subprocess\nsubprocess.run(['ls'])"
        rc, stdout, stderr = _run_code(code, with_guard=True)
        assert rc != 0
        assert "not allowed" in stderr

    def test_blocked_import_socket(self):
        code = "import socket"
        rc, stdout, stderr = _run_code(code, with_guard=True)
        assert rc != 0
        assert "not allowed" in stderr

    def test_blocked_import_shutil(self):
        code = "import shutil"
        rc, stdout, stderr = _run_code(code, with_guard=True)
        assert rc != 0
        assert "not allowed" in stderr


class TestNoGuardMode:
    """In 'none' mode, no guard is injected — everything is allowed."""

    def test_os_allowed_without_guard(self):
        code = "import os\nprint(os.getcwd())"
        rc, stdout, stderr = _run_code(code, with_guard=False)
        assert rc == 0
        assert len(stdout.strip()) > 0
