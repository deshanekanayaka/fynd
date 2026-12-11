"""Reading one address over HTTP, the same way for every adapter.

Two adapters ask arXiv for something, and the link check of issue 8 asks
whichever publisher a paper's page belongs to. All of them must name Fynd and
wait between calls, so those rules live here once.
"""

import urllib.error
import urllib.request

# arXiv asks for a descriptive agent and a way to reach the person behind it.
USER_AGENT = "fynd/0.1 (https://github.com/deshanekanayaka/fynd)"

# What to wait before each call. arXiv asks for a few seconds between them.
PAUSE_SECONDS = 3

# The two answers that mean the page is not there. Every other status is
# either the page or a server that would not talk to us, and neither of those
# is a fact about the paper. Moved here from fynd.fulltext on 11 December, so
# the fetch and the link check of issue 8 read one definition.
MISSING = (404, 410)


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


def status_of(url: str, timeout: int = 30) -> int:
    """Ask one address for its status, and read none of the page.

    The headers only, which is what HEAD asks for, because the question is
    whether the address answers. A paper's page is often a whole publisher
    page, and the link check of issue 8 asks about twenty of them in a run.

    Args:
        url: The address to ask about.
        timeout: How long to wait for the answer, in seconds.

    Returns:
        The status the server sent, for example 200 or 404. A refusal is an
        answer about the page, so 404 and 410 come back as numbers here and
        not as errors.

    Raises:
        urllib.error.URLError: If there was no answer at all, such as a
            timeout, a refused connection or a name that would not resolve.
            None of those is a fact about the paper.
    """
    request = urllib.request.Request(
        url, method="HEAD", headers={"User-Agent": USER_AGENT}
    )
    try:
        with urllib.request.urlopen(request, timeout=timeout) as answer:
            return answer.status
    except urllib.error.HTTPError as error:
        return error.code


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
