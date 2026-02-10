"""
Task 2: Receive text, display with every 3rd word in UPPERCASE,
every 3rd letter in all words colored purple.

CLI usage:
    python task_02.py "some text here for demonstration purposes today"
"""

import sys


def process_text_plain(text: str) -> str:
    """Process text: every 3rd word (1-indexed) uppercased."""
    words = text.split()
    result = []
    for i, word in enumerate(words):
        if (i + 1) % 3 == 0:
            result.append(word.upper())
        else:
            result.append(word)
    return " ".join(result)


def process_text_html(text: str) -> str:
    """Process text: every 3rd word uppercased, every 3rd letter purple (HTML)."""
    words = text.split()
    processed_words = []

    for i, word in enumerate(words):
        if (i + 1) % 3 == 0:
            word = word.upper()

        # Color every 3rd letter (1-indexed) purple within each word
        letters = []
        letter_index = 0
        for char in word:
            if char.isalpha():
                letter_index += 1
                if letter_index % 3 == 0:
                    letters.append(f'<span style="color: purple;">{char}</span>')
                else:
                    letters.append(char)
            else:
                letters.append(char)
        processed_words.append("".join(letters))

    return " ".join(processed_words)


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python task_02.py \"some text here\"")
        sys.exit(1)

    text = " ".join(sys.argv[1:])
    print("Original:", text)
    print("Processed:", process_text_plain(text))
    print("(Run via web server to see colored HTML output)")


if __name__ == "__main__":
    main()
