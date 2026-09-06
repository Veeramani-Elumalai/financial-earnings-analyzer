import re

def clean_transcript_text(raw_text: str) -> str:
    """
    Cleans raw transcript text while preserving critical financial details,
    speaker labels, Q&A formatting, numbers, percentages, and currencies.
    """
    if not raw_text:
        return ""

    # Remove Markdown horizontal rules / separators like --- or ***
    cleaned = re.sub(r'^[ \t]*[-*_]{3,}[ \t]*$', '', raw_text, flags=re.MULTILINE)

    # Replace windows carriage returns
    cleaned = cleaned.replace('\r\n', '\n').replace('\r', '\n')

    # Normalize multiple tabs or non-newline spaces into a single space
    cleaned = re.sub(r'[ \t]+', ' ', cleaned)

    # Normalize 3+ consecutive newlines into double newlines (preserving paragraph breaks)
    cleaned = re.sub(r'\n{3,}', '\n\n', cleaned)

    # Trim leading/trailing whitespace per line while keeping double newlines
    lines = [line.strip() for line in cleaned.split('\n')]
    cleaned = '\n'.join(lines)

    # Collapse empty paragraph trailing spaces
    cleaned = re.sub(r'\n\s+\n', '\n\n', cleaned)

    return cleaned.strip()
