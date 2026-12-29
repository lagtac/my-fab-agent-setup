"""Expected, user-facing errors with exit codes."""

from __future__ import annotations


class BenchError(Exception):
    """An expected error. Carries the process exit code (2 for input errors)."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message
        self.exit_code = 2
