"""The four free checks that stand between a quoted sentence and the first
paid call.

They run in one order, cheapest first, and the order is the rule: the paper's
date, the quote in the full text, the paper's title, then the link. The date
check needs no words, so the pipeline runs it before the fetch, and a paper
that is too old costs nothing at all. The link check is last because it is the
only one that asks a server anything, so only a paper that already passed
three checks is worth a request. (27 November)

A failure does not always drop the same thing. A paper that fails on its date,
its title or its link is a paper no proposal may cite, so every quote from it
goes with it and the rows are deleted. A quote the paper does not hold is one bad sentence from a paper
that has already proved it holds real ones, so that quote goes and the others
carry on. (27 November)

The checks hand their verdict back to the caller as well as writing it down,
because the search loop of issue 5 reads these outcomes to decide whether to
try a different query.
"""

import time
from collections.abc import Callable

from fynd import web
from fynd.adapters import Gap
from fynd.quotes import bare_letters, position_in

# Below this, the paper's page is there. A redirect is there too, which is why
# the line sits at 400 and not at 300: a publisher moving every paper to a new
# address is not a dead link. Above it, only web.MISSING means the page is
# gone. A publisher that answers 403 to a scripted request, 405 because it
# refuses HEAD, or 429 because a run asked about twenty papers in a row, has
# told us nothing about the paper.
PAGE_IS_THERE = 400


def is_too_old(year: int, oldest_year: int) -> bool:
    """Say whether a paper is older than a run is allowed to read.

    Args:
        year: The year the paper was published.
        oldest_year: The earliest year this run accepts.

    Returns:
        True when the paper is too old to use. A gap stated more than five
        years ago has usually been filled since, and a student needs a project
        nobody has finished yet.
    """
    return year < oldest_year


def title_is_in(title: str, paper: str) -> bool:
    """Say whether the paper's words hold the title the search service gave.

    This is the check that catches a fetch that read the wrong document. Three
    of the four routes of issue 6 ask another service by title, and such a
    service answers with the closest paper it holds, which is not always the
    paper asked for. The measurement of 8 December found one of three free
    copies was the authors' reply to the reviewers.

    The letters and not the words, by fynd.quotes.bare_letters, which is the
    same rule the fetch of issue 6 uses to refuse a wrong work from OpenAlex.
    One function for both, so the fetch and the check can never disagree about
    what two titles matching means. The reason it is the letters is in that
    function: a parsed PDF breaks a title across a line and carries ligatures,
    and a word by word comparison drops papers that are the right ones.

    Every route has to put the paper's own title in the words it hands back,
    or this check refuses every paper it reads. That is a rule about the fetch
    and it is written down in fynd.fulltext.

    Args:
        title: The title as the search service recorded it.
        paper: The whole paper, as fynd.quotes.join_sections returned it.

    Returns:
        True when the letters of the title sit in the paper. A title written
        in a script that leaves no letters to compare is True, because a check
        that cannot run must not be the thing that drops a paper.
    """
    wanted = bare_letters(title)
    return not wanted or wanted in bare_letters(paper)


def quotes_in_the_paper(
    gaps: list[tuple[str, Gap]], paper: str
) -> tuple[list[tuple[str, Gap]], list[tuple[str, Gap]]]:
    """Split stored quotes into the ones the paper holds and the ones it does not.

    Args:
        gaps: The quote id and the gap of every quote this paper carries.
        paper: The whole paper, as fynd.quotes.join_sections returned it.

    Returns:
        The quotes to keep and the quotes to drop, each in the order they were
        given. The dropped quotes come back whole and not as a count, because
        the caller deletes those rows and the replay of issue 27 shows a
        visitor which sentence failed.
    """
    kept: list[tuple[str, Gap]] = []
    dropped: list[tuple[str, Gap]] = []
    for quote_id, gap in gaps:
        if position_in(gap.sentence, paper) is None:
            dropped.append((quote_id, gap))
        else:
            kept.append((quote_id, gap))
    return kept, dropped


class HttpLinkCheck:
    """Asks a paper's own page whether it is still there.

    One request per paper, and it asks for the headers only, because the
    question is whether the address answers and not what it says. The words of
    the paper were read at step 2 from whichever free copy exists, which is
    often not this address at all.
    """

    def __init__(
        self,
        status_of: Callable[[str], int] = web.status_of,
        pause_seconds: float = web.PAUSE_SECONDS,
    ):
        """
        Args:
            status_of: What asks one address for its status. A test hands in
                its own, so the suite needs no network.
            pause_seconds: How long to wait before each call. A run checks up
                to twenty links, and most of them are one service.
        """
        self.status_of = status_of
        self.pause_seconds = pause_seconds

    def opens(self, url: str) -> bool | None:
        """Say whether the paper's page answers.

        Args:
            url: The address the search service gave for the paper.

        Returns:
            True for a page that is there, False for one the server says is
            gone, and None for every other answer and for no answer at all.
            None is not a fact about the paper, so the paper keeps its pending
            outcome and the next run asks again. That is the same split the
            fetch step of issue 6 already makes between unreadable and
            unreachable.
        """
        time.sleep(self.pause_seconds)
        try:
            status = self.status_of(url)
        except OSError:
            # Every way of reaching nobody: a timeout, a refused connection, a
            # name that would not resolve, and a server that closed the
            # connection on a HEAD request. OSError rather than URLError,
            # because urllib wraps only some of them and the rest arrive from
            # http.client as they are. One escaping here would end the run.
            return None
        if status in web.MISSING:
            return False
        return True if status < PAGE_IS_THERE else None
