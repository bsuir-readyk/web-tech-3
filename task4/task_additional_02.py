"""Task Additional 02 - FileSystemObject class.

Represents a file or directory with name, size, and type.
Reads the current directory contents.
"""

import os


class FileSystemObject:
    """Represents a file system entry with name, size, and type."""

    def __init__(self, name: str, size: int, obj_type: str):
        self.name = name
        self.size = size
        self.obj_type = obj_type

    def get_size(self, unit: str = "B") -> float:
        """Return size in the specified unit (B, KB, MB, GB)."""
        divisors = {
            "B": 1,
            "KB": 1024,
            "MB": 1024 ** 2,
            "GB": 1024 ** 3,
        }
        if unit not in divisors:
            raise ValueError(f"Unknown unit '{unit}'. Use B, KB, MB, or GB.")
        return round(self.size / divisors[unit], 4)

    def to_dict(self, unit: str = "B") -> dict:
        """Return info as a dict."""
        return {
            "name": self.name,
            "type": self.obj_type,
            "size": self.get_size(unit),
            "unit": unit,
        }

    @staticmethod
    def scan_directory(path: str = ".") -> list["FileSystemObject"]:
        """Scan a directory and return a list of FileSystemObject instances."""
        objects = []
        try:
            entries = sorted(os.listdir(path))
        except PermissionError:
            return objects

        for entry in entries:
            if entry.startswith("."):
                continue
            full_path = os.path.join(path, entry)
            try:
                stat = os.stat(full_path)
                obj_type = "directory" if os.path.isdir(full_path) else "file"
                objects.append(FileSystemObject(entry, stat.st_size, obj_type))
            except (PermissionError, OSError):
                continue

        return objects


def demo(path: str = ".", unit: str = "KB") -> list[dict]:
    """Scan current directory and return file info."""
    objects = FileSystemObject.scan_directory(path)
    return [obj.to_dict(unit) for obj in objects]


if __name__ == "__main__":
    import json
    import sys

    p = sys.argv[1] if len(sys.argv) > 1 else "."
    u = sys.argv[2] if len(sys.argv) > 2 else "KB"
    print(json.dumps(demo(p, u), indent=2))
