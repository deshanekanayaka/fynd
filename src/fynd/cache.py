"""One answer from an outside service, kept on disk for a while.

Two adapters need the same thing: ask once, reuse the answer during
development, and never keep an answer that turned out to be rubbish. The rules
live here so they are the same in both.

Nothing here is Fynd's data. The folder is a working copy that is thrown away
and fetched again, which is what R4 of docs/PRD.md allows for a paper whose
licence does not let Fynd store it.
"""

import hashlib
import pathlib
import time
from collections.abc import Callable

# How long an answer is served before the service is asked again.
DEFAULT_DAYS = 1


def answer(
    cache_dir: pathlib.Path,
    key: str,
    fetch: Callable[[], str],
    check: Callable[[str], None] | None = None,
    max_age_days: float = DEFAULT_DAYS,
    suffix: str = ".txt",
) -> str:
    """Read one answer, from disk if it was read recently enough.

    Args:
        cache_dir: The folder the answers sit in. It is created if missing.
        key: What the answer is for, usually a URL. Two different keys never
            share a file.
        fetch: What to call when there is no fresh answer on disk.
        check: Something that raises if the answer is not what it should be.
            An answer that fails it is never written, because a saved error
            page would be served until somebody deleted it by hand.
        max_age_days: How old a saved answer may be and still be used.
        suffix: The file ending, which only matters when you open the folder.

    Returns:
        The answer, from disk or from the service.
    """
    cache_dir.mkdir(parents=True, exist_ok=True)
    # The name is a hash of the key, because a key holds spaces, slashes and
    # colons, and none of those belong in a file name.
    saved = cache_dir / f"{hashlib.sha256(key.encode()).hexdigest()}{suffix}"
    if saved.exists() and time.time() - saved.stat().st_mtime < max_age_days * 86400:
        return saved.read_text(encoding="utf-8")
    body = fetch()
    if check is not None:
        check(body)
    saved.write_text(body, encoding="utf-8")
    return body
