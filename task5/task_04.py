"""Task 4: Count frequency of each letter in text."""


def count_letters(text: str) -> dict:
    """Count frequency of each letter in text (case-insensitive, letters only).

    Returns a dict with keys: text, frequencies (sorted by count desc, then letter).
    """
    text_lower = text.lower()
    freq: dict[str, int] = {}

    for char in text_lower:
        if char.isalpha():
            freq[char] = freq.get(char, 0) + 1

    # Sort by count descending, then by letter ascending
    sorted_freq = dict(sorted(freq.items(), key=lambda x: (-x[1], x[0])))

    return {
        "text": text,
        "frequencies": sorted_freq,
    }


if __name__ == "__main__":
    import sys

    sample = sys.argv[1] if len(sys.argv) > 1 else "hello world"
    result = count_letters(sample)
    print(f"Text: {result['text']}")
    print("Frequencies:")
    for letter, count in result["frequencies"].items():
        print(f"  {letter}: {count}")
