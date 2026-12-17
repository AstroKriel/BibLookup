## { MODULE

##
## === DEPENDENCIES
##

## stdlib
from pathlib import Path

## third-party
import requests

##
## === RESPONSES
## responses captured from each source on 2026-12-17, served back to the source modules in place of a request.
##

FIXTURES_DIR = Path(__file__).parent / "fixtures"


def make_response(
    *,
    content_text: str,
    status_code: int,
    content_type: str,
) -> requests.Response:
    response = requests.Response()
    response.status_code = status_code
    response._content = content_text.encode("utf-8")
    response.encoding = "utf-8"
    response.headers["Content-Type"] = content_type
    return response


def load_saved_response(
    *,
    file_name: str,
    status_code: int,
    content_type: str,
) -> requests.Response:
    return make_response(
        content_text=(FIXTURES_DIR / file_name).read_text(),
        status_code=status_code,
        content_type=content_type,
    )


## } MODULE
