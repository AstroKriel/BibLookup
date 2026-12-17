## { MODULE

##
## === DEPENDENCIES
##

## third-party
import requests

## local
from bib_lookup import source_answers
from bib_lookup.sources import request_settings

##
## === SETTINGS
##

_BIBTEX_MEDIA_TYPE = "application/x-bibtex"
_NOT_FOUND_STATUS_CODE = 404
## the registration agency of the DOI cannot serve the requested format
_NOT_ACCEPTABLE_STATUS_CODE = 406

##
## === REQUESTS
##


def _get_failure_reason(
    response: requests.Response,
) -> source_answers.FailureReasons | None:
    content_type = response.headers.get("Content-Type", "")
    bibtex_was_served = content_type.startswith(_BIBTEX_MEDIA_TYPE)
    if (response.status_code == 200) and bibtex_was_served:
        return None
    elif response.status_code == 200:
        return source_answers.FailureReasons.NO_BIBTEX_SERVED
    elif response.status_code == _NOT_ACCEPTABLE_STATUS_CODE:
        return source_answers.FailureReasons.NO_BIBTEX_SERVED
    elif response.status_code == _NOT_FOUND_STATUS_CODE:
        return source_answers.FailureReasons.NOT_FOUND
    elif response.status_code == request_settings.RATE_LIMITED_STATUS_CODE:
        return source_answers.FailureReasons.RATE_LIMITED
    else:
        return source_answers.FailureReasons.UNREACHABLE


def fetch_doi_org_entry(
    *,
    doi: str,
) -> source_answers.SourceAnswer:
    """Fetch the BibTeX entry the registration agency of `doi` serves through doi.org, e.g. Crossref or DataCite."""
    try:
        response = requests.get(
            f"https://doi.org/{doi}",
            headers={
                "Accept": _BIBTEX_MEDIA_TYPE,
                "User-Agent": request_settings.USER_AGENT,
            },
            timeout=request_settings.REQUEST_TIMEOUT_SECONDS,
        )
    except requests.RequestException:
        return source_answers.FailureReasons.UNREACHABLE
    failure_reason = _get_failure_reason(response)
    if failure_reason is not None:
        return failure_reason
    else:
        return response.text


## } MODULE
