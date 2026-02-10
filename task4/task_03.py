"""Task 03 - Logger class.

Logs messages with datetime prefix to screen or file.
"""

import os
from datetime import datetime


class Logger:
    """Logs messages with a datetime prefix to screen or file."""

    def __init__(self, output: str = "screen", filename: str | None = None):
        if output not in ("screen", "file"):
            raise ValueError(f"output must be 'screen' or 'file', got '{output}'")
        if output == "file" and not filename:
            raise ValueError("filename is required when output='file'")
        self.output = output
        self.filename = filename
        self._messages: list[str] = []

    def log(self, message: str) -> str:
        """Log a message with datetime prefix. Returns the formatted message."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        formatted = f"[{timestamp}] {message}"
        self._messages.append(formatted)

        if self.output == "screen":
            print(formatted)
        elif self.output == "file" and self.filename:
            os.makedirs(os.path.dirname(self.filename) or ".", exist_ok=True)
            with open(self.filename, "a", encoding="utf-8") as f:
                f.write(formatted + "\n")

        return formatted

    def get_messages(self) -> list[str]:
        """Return all logged messages."""
        return list(self._messages)


def demo(message: str = "Hello, World!", output: str = "screen") -> str:
    """Log a demo message and return it."""
    logger = Logger(output=output, filename="logs/demo.log" if output == "file" else None)
    return logger.log(message)


if __name__ == "__main__":
    import sys

    msg = sys.argv[1] if len(sys.argv) > 1 else "Hello from Logger!"
    out = sys.argv[2] if len(sys.argv) > 2 else "screen"
    demo(msg, out)
