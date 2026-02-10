"""Bonus Task 1: Analyze directory for duplicate files (same content)."""

import hashlib
import os


def hash_file(filepath: str, chunk_size: int = 8192) -> str:
    """Compute SHA-256 hash of a file."""
    sha256 = hashlib.sha256()
    with open(filepath, "rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            sha256.update(chunk)
    return sha256.hexdigest()


def find_duplicates(path: str) -> dict:
    """Find duplicate files in a directory by comparing content hashes.

    Returns a dict with keys: path, duplicates (list of groups), total_files, duplicate_count.
    """
    if not os.path.isdir(path):
        raise ValueError(f"Path is not a directory: {path}")

    # Map hash -> list of file paths
    hash_map: dict[str, list[str]] = {}
    total_files = 0

    for dirpath, _dirnames, filenames in os.walk(path):
        for filename in filenames:
            filepath = os.path.join(dirpath, filename)
            if os.path.islink(filepath):
                continue
            try:
                file_hash = hash_file(filepath)
                hash_map.setdefault(file_hash, []).append(filepath)
                total_files += 1
            except OSError:
                pass

    # Filter to only groups with duplicates
    duplicates = []
    duplicate_file_count = 0
    for file_hash, paths in hash_map.items():
        if len(paths) > 1:
            duplicates.append({
                "hash": file_hash[:16] + "...",
                "files": paths,
                "count": len(paths),
            })
            duplicate_file_count += len(paths)

    return {
        "path": path,
        "total_files": total_files,
        "duplicate_groups": len(duplicates),
        "duplicate_file_count": duplicate_file_count,
        "duplicates": duplicates,
    }


if __name__ == "__main__":
    import sys

    target = sys.argv[1] if len(sys.argv) > 1 else "."
    result = find_duplicates(target)
    print(f"Directory: {result['path']}")
    print(f"Total files: {result['total_files']}")
    print(f"Duplicate groups: {result['duplicate_groups']}")
    if result["duplicates"]:
        for group in result["duplicates"]:
            print(f"\n  Hash: {group['hash']} ({group['count']} files)")
            for f in group["files"]:
                print(f"    - {f}")
    else:
        print("No duplicates found.")
