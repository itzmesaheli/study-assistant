"""Preprocessing module: cleans note text and splits it into chunks."""
import re


def clean_text(text):
    """Remove bullet symbols, extra spaces and blank lines."""
    lines = []
    for line in text.splitlines():
        line = re.sub(r"^\s*[*•#>-]+\s+", "", line)  # bullet at line start
        line = " ".join(line.split())                # extra spaces and tabs
        if line:
            lines.append(line)
    return "\n".join(lines)


def split_into_chunks(text, max_words=200):
    """Split text into chunks of at most max_words, keeping lines whole."""
    if max_words < 1:
        raise ValueError("max_words must be at least 1")

    chunks = []
    current = []
    for line in text.splitlines():
        words = line.split()
        # start a new chunk if this line does not fit in the current one
        if current and len(current) + len(words) > max_words:
            chunks.append(" ".join(current))
            current = []
        current.extend(words)
        # a single very long line has to be cut
        while len(current) > max_words:
            chunks.append(" ".join(current[:max_words]))
            current = current[max_words:]
    if current:
        chunks.append(" ".join(current))
    return chunks
