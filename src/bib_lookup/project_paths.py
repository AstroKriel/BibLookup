## { MODULE

##
## === DEPENDENCIES
##

## stdlib
import os
from pathlib import Path

##
## === PATHS
## every path sits under `BIBLOOKUP_ROOT`, read when a lookup first needs it, so `--help` works without it.
##

PROJECT_ROOT_VARIABLE_NAME = "BIBLOOKUP_ROOT"


def get_project_root() -> Path | None:
    """Return the repo `BIBLOOKUP_ROOT` names, or `None` when it is not set."""
    project_root_text = os.environ.get(PROJECT_ROOT_VARIABLE_NAME, "")
    project_root_is_set = project_root_text != ""
    if project_root_is_set:
        return Path(project_root_text).resolve()
    else:
        return None


def get_scix_token_path(
    project_root: Path,
) -> Path:
    return project_root / "configs" / "scix.secret"


def read_scix_token(
    token_path: Path,
) -> str | None:
    """Return the SciX token stored in `token_path`, or `None` when the file is missing or empty."""
    if token_path.is_file():
        token = token_path.read_text().strip()
    else:
        token = ""
    token_is_empty = token == ""
    if token_is_empty:
        return None
    else:
        return token


## } MODULE
