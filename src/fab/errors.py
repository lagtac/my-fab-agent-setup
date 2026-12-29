"""Expected, user-facing errors with exit codes."""

from __future__ import annotations


class FabError(Exception):
    """An expected error. Carries the process exit code (2 input, 1 conflict)."""

    def __init__(self, message: str, exit_code: int = 2) -> None:
        super().__init__(message)
        self.message = message
        self.exit_code = exit_code
