## { MODULE

##
## === DEPENDENCIES
##

## stdlib
import time
from dataclasses import dataclass
from xml.etree import ElementTree

## third-party
import requests

## local
from bib_lookup import identifiers, source_answers
from bib_lookup.sources import request_settings

##
## === SETTINGS
##

_API_URL = "https://export.arxiv.org/api/query"
_BIBTEX_URL = "https://arxiv.org/bibtex"
_NOT_FOUND_STATUS_CODE = 404
## arXiv asks automated clients for at most one request every three seconds
MIN_SECONDS_BETWEEN_REQUESTS = 3.0
_ATOM_NAMESPACES = {
    "atom": "http://www.w3.org/2005/Atom",
    "arxiv": "http://arxiv.org/schemas/atom",
}

##
## === DATA TYPES
##


@dataclass(frozen=True)
class ArxivRecord:
    """What the authors told arXiv about a journal version; `journal_doi` is `None` when they gave none."""
    journal_doi: str | None


@dataclass
class RequestPacer:
    """Keeps requests at least `min_seconds_between_requests` apart, waiting before a request that comes too soon."""
    min_seconds_between_requests: float
    previous_request_time: float | None = None

    def wait_for_turn(
        self,
    ) -> None:
        if self.previous_request_time is None:
            remaining_seconds = 0.0
        else:
            elapsed_seconds = time.monotonic() - self.previous_request_time
            remaining_seconds = self.min_seconds_between_requests - elapsed_seconds
        if remaining_seconds > 0:
            time.sleep(remaining_seconds)
        self.previous_request_time = time.monotonic()


##
## === REQUESTS
##


def _get_failure_reason(
    status_code: int,
) -> source_answers.FailureReasons | None:
    if status_code == 200:
        return None
    elif status_code == _NOT_FOUND_STATUS_CODE:
        return source_answers.FailureReasons.NOT_FOUND
    elif status_code == request_settings.RATE_LIMITED_STATUS_CODE:
        return source_answers.FailureReasons.RATE_LIMITED
    else:
        return source_answers.FailureReasons.UNREACHABLE


def _extract_arxiv_record(
    feed_text: str,
) -> ArxivRecord | source_answers.FailureReasons:
    feed = ElementTree.fromstring(feed_text)
    entry = feed.find("atom:entry", _ATOM_NAMESPACES)
    if entry is None:
        return source_answers.FailureReasons.NOT_FOUND
    else:
        return ArxivRecord(
            journal_doi=entry.findtext("arxiv:doi", namespaces=_ATOM_NAMESPACES),
        )


def fetch_arxiv_record(
    *,
    arxiv_id: identifiers.ArxivId,
    request_pacer: RequestPacer,
) -> ArxivRecord | source_answers.FailureReasons:
    """Read what the authors told arXiv about the paper; a version that does not exist is not found."""
    request_pacer.wait_for_turn()
    try:
        response = requests.get(
            _API_URL,
            params={"id_list": arxiv_id.text},
            headers={"User-Agent": request_settings.USER_AGENT},
            timeout=request_settings.REQUEST_TIMEOUT_SECONDS,
        )
    except requests.RequestException:
        return source_answers.FailureReasons.UNREACHABLE
    failure_reason = _get_failure_reason(response.status_code)
    if failure_reason is not None:
        return failure_reason
    else:
        return _extract_arxiv_record(response.text)


def fetch_arxiv_entry(
    *,
    arxiv_id: identifiers.ArxivId,
    request_pacer: RequestPacer,
) -> source_answers.SourceAnswer:
    """Fetch the BibTeX entry arXiv serves for the paper; a version that does not exist is not found."""
    request_pacer.wait_for_turn()
    try:
        response = requests.get(
            f"{_BIBTEX_URL}/{arxiv_id.text}",
            headers={"User-Agent": request_settings.USER_AGENT},
            timeout=request_settings.REQUEST_TIMEOUT_SECONDS,
        )
    except requests.RequestException:
        return source_answers.FailureReasons.UNREACHABLE
    failure_reason = _get_failure_reason(response.status_code)
    if failure_reason is not None:
        return failure_reason
    else:
        return response.text


## } MODULE
