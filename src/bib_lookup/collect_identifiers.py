## { MODULE

##
## === DEPENDENCIES
##

## stdlib
from dataclasses import dataclass

## local
from bib_lookup import identifiers, source_answers
from bib_lookup.sources import arxiv, scix

##
## === DATA TYPES
##


@dataclass(frozen=True)
class FoundArxivId:
    """An arXiv id, and the source that supplied it; `found_by` is `None` when it is the input."""
    arxiv_id: identifiers.ArxivId
    found_by: source_answers.Sources | None


@dataclass(frozen=True)
class FoundDoi:
    """The DOI given, or else a journal DOI, and the source that supplied it; never an arXiv preprint DOI."""
    doi: str
    found_by: source_answers.Sources | None


@dataclass(frozen=True)
class CollectedIdentifiers:
    arxiv_id: FoundArxivId | None
    doi: FoundDoi | None
    bibcode: str | None


##
## === COLLECTING
##


def _get_journal_doi(
    doi_texts: tuple[str, ...],
) -> str | None:
    journal_doi_texts = [
        _doi_text
        for _doi_text in doi_texts
        if not identifiers.check_is_preprint_doi(_doi_text)
    ]
    journal_doi_is_missing = len(journal_doi_texts) == 0
    if journal_doi_is_missing:
        return None
    else:
        return journal_doi_texts[0]


def _find_scix_arxiv_id(
    scix_record: scix.ScixRecord | None,
) -> FoundArxivId | None:
    if scix_record is None:
        arxiv_id_texts: tuple[str, ...] = ()
    else:
        arxiv_id_texts = scix_record.arxiv_ids
    parsed_arxiv_ids = [
        identifiers.get_arxiv_id(_arxiv_id_text)
        for _arxiv_id_text in arxiv_id_texts
    ]
    scix_arxiv_ids = [
        _arxiv_id
        for _arxiv_id in parsed_arxiv_ids
        if _arxiv_id is not None
    ]
    scix_arxiv_id_is_missing = len(scix_arxiv_ids) == 0
    if scix_arxiv_id_is_missing:
        return None
    else:
        return FoundArxivId(
            arxiv_id=scix_arxiv_ids[0],
            found_by=source_answers.Sources.SCIX,
        )


def _collect_arxiv_id(
    *,
    paper_identifier: identifiers.PaperIdentifier,
    scix_record: scix.ScixRecord | None,
) -> FoundArxivId | None:
    if isinstance(paper_identifier, identifiers.ArxivId):
        return FoundArxivId(
            arxiv_id=paper_identifier,
            found_by=None,
        )
    else:
        return _find_scix_arxiv_id(scix_record)


def _find_journal_doi(
    *,
    scix_record: scix.ScixRecord | None,
    arxiv_record: arxiv.ArxivRecord | None,
) -> FoundDoi | None:
    if scix_record is None:
        scix_journal_doi = None
    else:
        scix_journal_doi = _get_journal_doi(scix_record.dois)
    if (arxiv_record is None) or (arxiv_record.journal_doi is None):
        arxiv_journal_doi = None
    else:
        arxiv_journal_doi = _get_journal_doi((arxiv_record.journal_doi,))
    if scix_journal_doi is not None:
        return FoundDoi(
            doi=scix_journal_doi,
            found_by=source_answers.Sources.SCIX,
        )
    elif arxiv_journal_doi is not None:
        return FoundDoi(
            doi=arxiv_journal_doi,
            found_by=source_answers.Sources.ARXIV,
        )
    else:
        return None


def _collect_doi(
    *,
    paper_identifier: identifiers.PaperIdentifier,
    scix_record: scix.ScixRecord | None,
    arxiv_record: arxiv.ArxivRecord | None,
) -> FoundDoi | None:
    if isinstance(paper_identifier, identifiers.Doi):
        return FoundDoi(
            doi=paper_identifier.text,
            found_by=None,
        )
    else:
        return _find_journal_doi(
            scix_record=scix_record,
            arxiv_record=arxiv_record,
        )


def collect_identifiers(
    *,
    paper_identifier: identifiers.PaperIdentifier,
    scix_record: scix.ScixRecord | None,
    arxiv_record: arxiv.ArxivRecord | None,
) -> CollectedIdentifiers:
    """
    Combine the identifier given with what SciX and arXiv returned; either is `None` when it was not asked or gave
    nothing.

    The DOI is the one given; for an arXiv id it is a journal DOI from SciX, else from arXiv. An arXiv preprint DOI is
    never used: the input reads it as an arXiv id, and the sources list it beside the journal DOI.
    """
    if scix_record is None:
        bibcode = None
    else:
        bibcode = scix_record.bibcode
    return CollectedIdentifiers(
        arxiv_id=_collect_arxiv_id(
            paper_identifier=paper_identifier,
            scix_record=scix_record,
        ),
        doi=_collect_doi(
            paper_identifier=paper_identifier,
            scix_record=scix_record,
            arxiv_record=arxiv_record,
        ),
        bibcode=bibcode,
    )


## } MODULE
