"""Task 2: Calculate total size of files in a directory (including subdirectories)."""

import os


def format_size(size_bytes: int) -> str:
    """Format byte count into human-readable string with appropriate units."""
    if size_bytes == 0:
        return "0 B"

    units = ["B", "KB", "MB", "GB", "TB"]
    unit_index = 0
    size = float(size_bytes)

    while size >= 1024 and unit_index < len(units) - 1:
        size /= 1024
        unit_index += 1

    if unit_index == 0:
        return f"{int(size)} B"
    return f"{size:.2f} {units[unit_index]}"


def get_directory_size(path: str) -> dict:
    """Calculate the total size of all files in a directory recursively.

    Returns a dict with keys: total_bytes, formatted, file_count.
    """
    if not os.path.isdir(path):
        raise ValueError(f"Path is not a directory: {path}")

    total_bytes = 0
    file_count = 0

    for dirpath, _dirnames, filenames in os.walk(path):
        for filename in filenames:
            filepath = os.path.join(dirpath, filename)
            # Skip symbolic links
            if not os.path.islink(filepath):
                try:
                    total_bytes += os.path.getsize(filepath)
                    file_count += 1
                except OSError:
                    pass

    return {
        "path": path,
        "total_bytes": total_bytes,
        "formatted": format_size(total_bytes),
        "file_count": file_count,
    }


if __name__ == "__main__":
    import sys

    target = sys.argv[1] if len(sys.argv) > 1 else "."
    result = get_directory_size(target)
    print(f"Directory: {result['path']}")
    print(f"Total size: {result['formatted']} ({result['total_bytes']} bytes)")
    print(f"File count: {result['file_count']}")
