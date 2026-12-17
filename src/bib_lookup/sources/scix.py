## { MODULE

##
## === DEPENDENCIES
##

## stdlib
from dataclasses import dataclass
from typing import Any

## third-party
import requests

## local
from bib_lookup import identifiers, source_answers
from bib_lookup.sources import request_settings

##
## === SETTINGS
##

_API_URL = "https://api.adsabs.harvard.edu/v1"
_TOKEN_REJECTED_STATUS_CODE = 401
_ARXIV_IDENTIFIER_PREFIX = "arXiv:"

##
## === DATA TYPES
##


@dataclass(frozen=True)
class ScixRecord:
    """The identifiers SciX holds for one paper; `dois` may include the arXiv preprint DOI."""
    bibcode: str
    dois: tuple[str, ...]
    arxiv_ids: tuple[str, ...]


##
## === REQUESTS
##


def _get_failure_reason(
    status_code: int,
) -> source_answers.FailureReasons | None:
    if status_code == 200:
        return None
    elif status_code == _TOKEN_REJECTED_STATUS_CODE:
        return source_answers.FailureReasons.TOKEN_REJECTED
    elif status_code == request_settings.RATE_LIMITED_STATUS_CODE:
        return source_answers.FailureReasons.RATE_LIMITED
    else:
        return source_answers.FailureReasons.UNREACHABLE


def _get_headers(
    token: str,
) -> dict[str, str]:
    return {
        "Authorization": f"Bearer {token}",
        "User-Agent": request_settings.USER_AGENT,
    }


def _get_search_query(
    paper_identifier: identifiers.PaperIdentifier,
) -> str:
    if isinstance(paper_identifier, identifiers.ArxivId):
        return f'identifier:"{_ARXIV_IDENTIFIER_PREFIX}{paper_identifier.base_id}"'
    else:
        return f'doi:"{paper_identifier.text}"'


def _extract_scix_record(
    document: dict[str, Any],
) -> ScixRecord:
    arxiv_ids = tuple(
        _identifier.removeprefix(_ARXIV_IDENTIFIER_PREFIX)
        for _identifier in document.get("identifier", [])
        if _identifier.startswith(_ARXIV_IDENTIFIER_PREFIX)
    )
    return ScixRecord(
        bibcode=document["bibcode"],
        dois=tuple(document.get("doi", [])),
        arxiv_ids=arxiv_ids,
    )


def _extract_search_answer(
    response: requests.Response,
) -> ScixRecord | source_answers.FailureReasons:
    documents: list[dict[str, Any]] = response.json()["response"]["docs"]
    documents_are_missing = len(documents) == 0
    if documents_are_missing:
        return source_answers.FailureReasons.NOT_FOUND
    else:
        return _extract_scix_record(documents[0])


def _extract_export_answer(
    response: requests.Response,
) -> source_answers.SourceAnswer:
    entry: str = response.json()["export"]
    entry_is_empty = entry.strip() == ""
    if entry_is_empty:
        return source_answers.FailureReasons.NOT_FOUND
    else:
        return entry


def search_scix(
    *,
    paper_identifier: identifiers.PaperIdentifier,
    token: str,
) -> ScixRecord | source_answers.FailureReasons:
    """Find the paper on SciX by its arXiv id, without its version, or by its DOI."""
    try:
        response = requests.get(
            f"{_API_URL}/search/query",
            params={
                "q": _get_search_query(paper_identifier),
                "fl": "bibcode,doi,identifier",
            },
            headers=_get_headers(token),
            timeout=request_settings.REQUEST_TIMEOUT_SECONDS,
        )
    except requests.RequestException:
        return source_answers.FailureReasons.UNREACHABLE
    failure_reason = _get_failure_reason(response.status_code)
    if failure_reason is not None:
        return failure_reason
    else:
        return _extract_search_answer(response)


def export_scix_entry(
    *,
    bibcode: str,
    token: str,
) -> source_answers.SourceAnswer:
    """Fetch the BibTeX entry SciX holds for `bibcode`."""
    try:
        response = requests.post(
            f"{_API_URL}/export/bibtex",
            json={"bibcode": [bibcode]},
            headers=_get_headers(token),
            timeout=request_settings.REQUEST_TIMEOUT_SECONDS,
        )
    except requests.RequestException:
        return source_answers.FailureReasons.UNREACHABLE
    failure_reason = _get_failure_reason(response.status_code)
    if failure_reason is not None:
        return failure_reason
    else:
        return _extract_export_answer(response)


## } MODULE
