## { MODULE

##
## === DEPENDENCIES
##

## stdlib
import string
from dataclasses import dataclass
from typing import TypeAlias

##
## === FORMS
## the forms the user may type; anything else, a URL included, is rejected rather than parsed out.
##

_VERSION_SEPARATOR = "v"
## old-style archive names, e.g. `astro-ph`
_ARCHIVE_NAME_CHARACTERS = string.ascii_lowercase + "-"
_DOI_START = "10."
## the DataCite DOI arXiv gives every preprint, e.g. `10.48550/arXiv.2006.10256`; it names the preprint, never a journal version
_PREPRINT_DOI_START = "10.48550/arxiv."

##
## === DATA TYPES
##


@dataclass(frozen=True)
class ArxivId:
    """An arXiv id; `version` is `None` when the id names the paper rather than one version of it."""
    base_id: str
    version: int | None

    @property
    def text(
        self,
    ) -> str:
        if self.version is None:
            return self.base_id
        else:
            return f"{self.base_id}{_VERSION_SEPARATOR}{self.version}"


@dataclass(frozen=True)
class Doi:
    text: str


PaperIdentifier: TypeAlias = ArxivId | Doi

##
## === CHECKS
##


def _check_is_number(
    text: str,
) -> bool:
    """`True` iff `text` is one or more ASCII digits, e.g. `0309136`."""
    return text.isascii() and text.isdigit()


def _check_is_new_style_base_id(
    base_id: str,
) -> bool:
    """`True` iff `base_id` is `<yymm>.<number>`, with a 4 or 5 digit number, e.g. `2006.10256`."""
    year_month, _, number = base_id.partition(".")
    year_month_is_valid = _check_is_number(year_month) and (len(year_month) == 4)
    number_is_valid = _check_is_number(number) and (len(number) in (4, 5))
    return year_month_is_valid and number_is_valid


def _check_is_old_style_base_id(
    base_id: str,
) -> bool:
    """`True` iff `base_id` is `<archive>/<7 digits>`, with an optional subject class, e.g. `math.GT/0309136`."""
    archive, _, number = base_id.partition("/")
    archive_name, subject_separator, subject_class = archive.partition(".")
    if archive_name == "":
        archive_name_is_valid = False
    else:
        first_character_is_letter = archive_name[0] in string.ascii_lowercase
        characters_are_allowed = all((_character in _ARCHIVE_NAME_CHARACTERS) for _character in archive_name)
        archive_name_is_valid = first_character_is_letter and characters_are_allowed
    subject_class_is_given = subject_separator != ""
    if subject_class_is_given:
        characters_are_capitals = all((_character in string.ascii_uppercase) for _character in subject_class)
        subject_class_is_valid = (len(subject_class) == 2) and characters_are_capitals
    else:
        subject_class_is_valid = True
    number_is_valid = _check_is_number(number) and (len(number) == 7)
    return archive_name_is_valid and subject_class_is_valid and number_is_valid


def _check_is_doi(
    text: str,
) -> bool:
    """`True` iff `text` is `10.<4 to 9 digits>/<suffix>` with no spaces, e.g. `10.1038/s41586-020-2649-2`."""
    prefix, _, suffix = text.partition("/")
    registrant = prefix.removeprefix(_DOI_START)
    prefix_is_valid = prefix.startswith(_DOI_START) and _check_is_number(registrant) and (4 <= len(registrant) <= 9)
    suffix_is_valid = suffix != ""
    text_has_space = any(_character.isspace() for _character in text)
    return prefix_is_valid and suffix_is_valid and (not text_has_space)


def _get_wrapped_arxiv_id_text(
    doi_text: str,
) -> str | None:
    """Return what follows the start of an arXiv preprint DOI, in any case, or `None` if `doi_text` is not one."""
    doi_is_preprint = doi_text.lower().startswith(_PREPRINT_DOI_START)
    wrapped_text = doi_text[len(_PREPRINT_DOI_START) :]
    wrapped_text_is_given = doi_is_preprint and (wrapped_text != "")
    if wrapped_text_is_given:
        return wrapped_text
    else:
        return None


##
## === PARSING
##


def check_is_preprint_doi(
    doi_text: str,
) -> bool:
    """`True` iff `doi_text` is the DOI arXiv gives a preprint, e.g. `10.48550/arXiv.2006.10256`."""
    return _get_wrapped_arxiv_id_text(doi_text) is not None


def get_arxiv_id(
    text: str,
) -> ArxivId | None:
    """Return the arXiv id `text` is, or `None` if it is not one."""
    head, version_separator, tail = text.rpartition(_VERSION_SEPARATOR)
    version_is_given = (version_separator != "") and _check_is_number(tail)
    if version_is_given:
        base_id = head
        version = int(tail)
    else:
        base_id = text
        version = None
    base_id_is_valid = _check_is_new_style_base_id(base_id) or _check_is_old_style_base_id(base_id)
    if base_id_is_valid:
        return ArxivId(
            base_id=base_id,
            version=version,
        )
    else:
        return None


def _get_wrapped_arxiv_id(
    text: str,
) -> ArxivId | None:
    """Return the arXiv id an arXiv preprint DOI wraps, or `None` if `text` is not one."""
    wrapped_arxiv_id_text = _get_wrapped_arxiv_id_text(text)
    if wrapped_arxiv_id_text is not None:
        return get_arxiv_id(wrapped_arxiv_id_text)
    else:
        return None


def as_paper_identifier(
    text: str,
) -> PaperIdentifier:
    """
    Return the arXiv id or DOI that `text` is, exactly as typed; raise `ValueError` for anything else.

    An arXiv preprint DOI, e.g. `10.48550/arXiv.2006.10256`, is read as the arXiv id it wraps, since it names the
    preprint and not a journal version.
    """
    arxiv_id = get_arxiv_id(text)
    wrapped_arxiv_id = _get_wrapped_arxiv_id(text)
    text_is_doi = _check_is_doi(text)
    if arxiv_id is not None:
        return arxiv_id
    elif wrapped_arxiv_id is not None:
        return wrapped_arxiv_id
    elif text_is_doi:
        return Doi(text=text)
    else:
        raise ValueError(
            f"`{text}` is not an arXiv id or a DOI; give one as it is, e.g. `2006.10256` or `10.1038/s41586-020-2649-2`.",
        )


## } MODULE
