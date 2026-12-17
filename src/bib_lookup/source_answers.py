## { MODULE

##
## === DEPENDENCIES
##

## stdlib
from enum import Enum
from typing import TypeAlias

##
## === DATA TYPES
##


class Sources(Enum):
    """The sources, in the order they are shown; the first one with an entry is the default pick."""
    SCIX = "SciX"
    DOI_ORG = "doi.org"
    ARXIV = "arXiv"

    @property
    def position(
        self,
    ) -> int:
        return list(Sources).index(self) + 1


class FailureReasons(Enum):
    """Why a source gave no entry, so a missing paper is never confused with a source not asked or not reached."""
    NO_ACCEPTED_IDENTIFIER = "not asked: no identifier it accepts"
    NO_SCIX_TOKEN = "not asked: no SciX token"
    TOKEN_REJECTED = "token rejected"
    NOT_FOUND = "not found"
    NO_BIBTEX_SERVED = "no BibTeX served"
    RATE_LIMITED = "rate limited"
    UNREACHABLE = "could not be reached"

    @property
    def was_asked(
        self,
    ) -> bool:
        return (self is not FailureReasons.NO_ACCEPTED_IDENTIFIER) and (self is not FailureReasons.NO_SCIX_TOKEN)


##
## === TYPE ALIASES
##

## what one source gave: its BibTeX entry exactly as sent, or the reason it gave none
SourceAnswer: TypeAlias = str | FailureReasons


## } MODULE
