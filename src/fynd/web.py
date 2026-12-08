"""Reading one address over HTTP, the same way for every adapter.

Two adapters ask arXiv for something. Both must name Fynd, both must wait
between calls, and both must hand back text. Those rules live here once.
"""

import urllib.request

# arXiv asks for a descriptive agent and a way to reach the person behind it.
USER_AGENT = "fynd/0.1 (https://github.com/deshanekanayaka/fynd)"

# What to wait before each call. arXiv asks for a few seconds between them.
PAUSE_SECONDS = 3


def read_bytes(url: str, timeout: int = 30) -> bytes:
    """Read one address, exactly as it arrives.

    Args:
        url: The address to read.
        timeout: How long to wait for the answer, in seconds.

    Returns:
        The body of the answer, as the bytes the server sent. A PDF is read
        this way, because a PDF is not text and decoding it would break it.
    """
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as answer:
        return answer.read()


def read(url: str, timeout: int = 30) -> str:
    """Read one address.

    Args:
        url: The address to read.
        timeout: How long to wait for the answer, in seconds.

    Returns:
        The body of the answer, as text. Anything that is not valid UTF-8 is
        replaced rather than raised, because one odd character in an author's
        name must not lose a whole paper.
    """
    return read_bytes(url, timeout).decode("utf-8", "replace")
