"""Session-wide test setup.

- Materializes deterministic audio fixtures (sine / silence / noise) inside
  ``backend/tests/fixtures/`` so the original test-suite has real WAV files.
- Also copies the "voice-like" and "silence" fixtures to the legacy paths
  ``/tmp/voicelike.wav`` and ``/tmp/silence.wav`` that ``backend_test.py``
  reads directly, so no test needs modification.
- Turns on test-mode (``TESTING=1``, ``ENV=test``) so backend code that reads
  those env-vars (e.g. the public-scan rate-limiter) can bypass IP throttling
  during tests. Production is unaffected — nothing sets these outside pytest.
"""
from __future__ import annotations

import os
import shutil
from pathlib import Path

# Enable test-mode BEFORE anything imports backend modules that read env at
# import-time.  Both flags are honoured by the codebase; either is sufficient.
os.environ.setdefault("TESTING", "1")
os.environ.setdefault("ENV", "test")

from tests.fixtures.generate_fixtures import generate  # noqa: E402


def pytest_configure(config):  # noqa: D401 - pytest hook
    """Generate WAV fixtures once per session; expose legacy /tmp paths."""
    fixtures = generate(force=False)
    # Legacy paths hard-coded in backend_test.py
    _copy(fixtures["sine.wav"], Path("/tmp/voicelike.wav"))
    _copy(fixtures["silence.wav"], Path("/tmp/silence.wav"))


def _copy(src: Path, dst: Path) -> None:
    try:
        if dst.exists() and dst.stat().st_size == src.stat().st_size:
            return
        shutil.copyfile(src, dst)
    except OSError:
        # Best-effort — /tmp is writable everywhere we ship, but never fail
        # collection if it is not.
        pass
