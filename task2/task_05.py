"""
Task 05: Read arbitrary words and find the longest word(s).

CLI usage: python task_05.py word1 word2 word3 ...
Web usage: GET /task05?words=hello,world,foo
"""

import sys


def find_longest(words: list[str]) -> tuple[int, list[str]]:
    """
    Find the longest word(s) in a list.
    Returns (max_length, list_of_longest_words).
    """
    if not words:
        return 0, []
    max_len = max(len(w) for w in words)
    longest = [w for w in words if len(w) == max_len]
    return max_len, longest


def format_html(words: list[str], max_len: int, longest: list[str]) -> str:
    """Format results as an HTML page."""
    word_items = ""
    for w in words:
        highlight = ' style="background-color: #ffe066; font-weight: bold;"' if w in longest else ""
        word_items += f"<li{highlight}>{w} (length: {len(w)})</li>\n"

    longest_str = ", ".join(longest)
    return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Task 05 - Longest Word</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        h1 {{ color: #333; }}
        ul {{ font-size: 16px; line-height: 1.8; }}
        .result {{ font-size: 20px; margin: 20px 0; padding: 12px;
                   background: #e8f4e8; border-left: 4px solid #4caf50; }}
    </style>
</head>
<body>
    <h1>Task 05: Longest Word</h1>
    <h2>All words:</h2>
    <ul>
        {word_items}
    </ul>
    <div class="result">
        Longest word(s): <strong>{longest_str}</strong> (length: {max_len})
    </div>
</body>
</html>"""


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python task_05.py word1 word2 word3 ...")
        sys.exit(1)
    words = sys.argv[1:]
    max_len, longest = find_longest(words)
    print(f"Words: {', '.join(words)}")
    print(f"Longest ({max_len} chars): {', '.join(longest)}")
