"""
Task 4: Receive a string, reverse the word order.

Example:
    "раз два три четыре" -> "четыре три два раз"

CLI usage:
    python task_04.py "раз два три четыре"
"""

import sys


def reverse_words(text: str) -> str:
    """Reverse the order of words in the given text."""
    words = text.split()
    return " ".join(reversed(words))


def main() -> None:
    if len(sys.argv) < 2:
        print('Usage: python task_04.py "раз два три четыре"')
        sys.exit(1)

    text = " ".join(sys.argv[1:])
    result = reverse_words(text)
    print(f"Original: {text}")
    print(f"Reversed: {result}")


if __name__ == "__main__":
    main()
