## { MODULE

##
## === DEPENDENCIES
##

## stdlib
from pathlib import Path

## personal
from huginn import manage_log, manage_shell

## local
from bib_lookup import (
    collect_identifiers,
    identifiers,
    input_value_types,
    project_paths,
    source_answers,
)
from bib_lookup.sources import (
    arxiv,
    doi_org,
    scix,
)

##
## === INPUT
##


def _get_paper_identifier(
    identifier: identifiers.PaperIdentifier | None,
) -> identifiers.PaperIdentifier:
    if identifier is not None:
        return identifier
    else:
        return manage_log.ask(
            "arXiv id or DOI of the paper?",
            input_value_type=input_value_types.InputValueTypes.PAPER_IDENTIFIER,
        )


def _read_scix_token(
    project_root: Path,
) -> str | None:
    token_path = project_paths.get_scix_token_path(project_root)
    token = project_paths.read_scix_token(token_path)
    if token is None:
        manage_log.log_note(f"no SciX token in {token_path}, so SciX is not asked; see the README.")
    return token


def _get_scix_token() -> str | None:
    project_root = project_paths.get_project_root()
    if project_root is None:
        manage_log.log_note(
            f"`{project_paths.PROJECT_ROOT_VARIABLE_NAME}` is not set, so SciX is not asked; see the README.",
        )
        return None
    else:
        return _read_scix_token(project_root)


##
## === COLLECTING IDENTIFIERS
##


def _search_scix(
    *,
    paper_identifier: identifiers.PaperIdentifier,
    scix_token: str | None,
) -> scix.ScixRecord | source_answers.FailureReasons:
    if scix_token is None:
        return source_answers.FailureReasons.NO_SCIX_TOKEN
    else:
        return manage_shell.query_fn(
            fn=scix.search_scix,
            purpose="find the paper on SciX",
            fn_kwargs={
                "paper_identifier": paper_identifier,
                "token": scix_token,
            },
            items={"identifier": paper_identifier.text},
        )


def _fetch_arxiv_record(
    *,
    paper_identifier: identifiers.PaperIdentifier,
    request_pacer: arxiv.RequestPacer,
) -> arxiv.ArxivRecord | source_answers.FailureReasons:
    if isinstance(paper_identifier, identifiers.ArxivId):
        return manage_shell.query_fn(
            fn=arxiv.fetch_arxiv_record,
            purpose="read the journal DOI the authors gave arXiv",
            fn_kwargs={
                "arxiv_id": paper_identifier,
                "request_pacer": request_pacer,
            },
            items={"arXiv id": paper_identifier.text},
        )
    else:
        return source_answers.FailureReasons.NO_ACCEPTED_IDENTIFIER


def _check_version_exists(
    *,
    paper_identifier: identifiers.PaperIdentifier,
    arxiv_record: arxiv.ArxivRecord | source_answers.FailureReasons,
) -> None:
    version_is_missing = (
        isinstance(paper_identifier, identifiers.ArxivId)
        and (paper_identifier.version is not None)
        and (arxiv_record is source_answers.FailureReasons.NOT_FOUND)
    )
    if version_is_missing:
        manage_log.exit_with_error(
            f"arXiv has no `{paper_identifier.text}`; give a version that exists, or the id without its version.",
        )


def _collect_identifiers(
    *,
    paper_identifier: identifiers.PaperIdentifier,
    scix_search: scix.ScixRecord | source_answers.FailureReasons,
    arxiv_record: arxiv.ArxivRecord | source_answers.FailureReasons,
) -> collect_identifiers.CollectedIdentifiers:
    if isinstance(scix_search, scix.ScixRecord):
        scix_record = scix_search
    else:
        scix_record = None
    if isinstance(arxiv_record, arxiv.ArxivRecord):
        found_arxiv_record = arxiv_record
    else:
        found_arxiv_record = None
    return collect_identifiers.collect_identifiers(
        paper_identifier=paper_identifier,
        scix_record=scix_record,
        arxiv_record=found_arxiv_record,
    )


##
## === REPORTING IDENTIFIERS
##


def _get_found_by_text(
    found_by: source_answers.Sources | None,
) -> str:
    if found_by is None:
        return "given"
    else:
        return f"from {found_by.value}"


def _report_identifiers(
    collected_identifiers: collect_identifiers.CollectedIdentifiers,
) -> None:
    identifier_items: dict[str, object] = {}
    if collected_identifiers.arxiv_id is not None:
        arxiv_id_text = collected_identifiers.arxiv_id.arxiv_id.text
        found_by_text = _get_found_by_text(collected_identifiers.arxiv_id.found_by)
        identifier_items["arXiv id"] = f"{arxiv_id_text} ({found_by_text})"
    if collected_identifiers.doi is not None:
        found_by_text = _get_found_by_text(collected_identifiers.doi.found_by)
        identifier_items["DOI"] = f"{collected_identifiers.doi.doi} ({found_by_text})"
    if collected_identifiers.bibcode is not None:
        identifier_items["SciX bibcode"] = collected_identifiers.bibcode
    manage_log.log_outcome(
        "identifiers collected",
        status=manage_log.OutcomeStatus.SUCCESS,
        items=identifier_items,
    )


def _report_journal_version(
    *,
    collected_identifiers: collect_identifiers.CollectedIdentifiers,
    scix_search: scix.ScixRecord | source_answers.FailureReasons,
    arxiv_record: arxiv.ArxivRecord | source_answers.FailureReasons,
) -> None:
    """Say whether a journal version of an arXiv paper is known, naming only the sources that answered."""
    answered_source_names: list[str] = []
    if isinstance(scix_search, scix.ScixRecord):
        answered_source_names.append(source_answers.Sources.SCIX.value)
    if isinstance(arxiv_record, arxiv.ArxivRecord):
        answered_source_names.append(source_answers.Sources.ARXIV.value)
    no_source_answered = len(answered_source_names) == 0
    if collected_identifiers.doi is not None:
        found_by_text = _get_found_by_text(collected_identifiers.doi.found_by)
        manage_log.log_outcome(
            f"journal version known: {collected_identifiers.doi.doi} ({found_by_text})",
            status=manage_log.OutcomeStatus.SUCCESS,
        )
    elif no_source_answered:
        manage_log.log_outcome(
            "journal version unknown: neither SciX nor arXiv answered",
            status=manage_log.OutcomeStatus.WARNING,
        )
    else:
        manage_log.log_note(f"no journal version known to {' or '.join(answered_source_names)}")


def _report_version(
    arxiv_id: identifiers.ArxivId,
) -> None:
    if arxiv_id.version is not None:
        eprint_text = f"eprint = {{{arxiv_id.text}}}"
        manage_log.log_note(
            f"each source returns one entry per paper, not per version; to cite `{arxiv_id.text}`, write `{eprint_text}` by hand.",
        )


##
## === FETCHING ENTRIES
##


def _get_scix_answer(
    *,
    scix_search: scix.ScixRecord | source_answers.FailureReasons,
    scix_token: str | None,
) -> source_answers.SourceAnswer:
    if isinstance(scix_search, scix.ScixRecord):
        return manage_shell.query_fn(
            fn=scix.export_scix_entry,
            purpose="fetch the entry SciX holds",
            fn_kwargs={
                "bibcode": scix_search.bibcode,
                "token": scix_token,
            },
            items={"bibcode": scix_search.bibcode},
        )
    else:
        return scix_search


def _get_doi_org_answer(
    collected_identifiers: collect_identifiers.CollectedIdentifiers,
) -> source_answers.SourceAnswer:
    if collected_identifiers.doi is not None:
        return manage_shell.query_fn(
            fn=doi_org.fetch_doi_org_entry,
            purpose="fetch the entry doi.org serves",
            fn_kwargs={"doi": collected_identifiers.doi.doi},
            items={"DOI": collected_identifiers.doi.doi},
        )
    else:
        return source_answers.FailureReasons.NO_ACCEPTED_IDENTIFIER


def _get_arxiv_answer(
    *,
    collected_identifiers: collect_identifiers.CollectedIdentifiers,
    request_pacer: arxiv.RequestPacer,
) -> source_answers.SourceAnswer:
    if collected_identifiers.arxiv_id is not None:
        return manage_shell.query_fn(
            fn=arxiv.fetch_arxiv_entry,
            purpose="fetch the entry arXiv serves",
            fn_kwargs={
                "arxiv_id": collected_identifiers.arxiv_id.arxiv_id,
                "request_pacer": request_pacer,
            },
            items={"arXiv id": collected_identifiers.arxiv_id.arxiv_id.text},
        )
    else:
        return source_answers.FailureReasons.NO_ACCEPTED_IDENTIFIER


def _get_source_answer(
    *,
    source: source_answers.Sources,
    collected_identifiers: collect_identifiers.CollectedIdentifiers,
    scix_search: scix.ScixRecord | source_answers.FailureReasons,
    scix_token: str | None,
    request_pacer: arxiv.RequestPacer,
) -> source_answers.SourceAnswer:
    if source is source_answers.Sources.SCIX:
        return _get_scix_answer(
            scix_search=scix_search,
            scix_token=scix_token,
        )
    elif source is source_answers.Sources.DOI_ORG:
        return _get_doi_org_answer(collected_identifiers)
    else:
        return _get_arxiv_answer(
            collected_identifiers=collected_identifiers,
            request_pacer=request_pacer,
        )


##
## === REPORTING ENTRIES
##


def _report_source_answer(
    *,
    source_answer: source_answers.SourceAnswer,
    is_default_pick: bool,
) -> None:
    if isinstance(source_answer, source_answers.FailureReasons) and source_answer.was_asked:
        manage_log.log_outcome(
            source_answer.value,
            status=manage_log.OutcomeStatus.FAILURE,
        )
    elif isinstance(source_answer, source_answers.FailureReasons):
        manage_log.log_outcome(
            source_answer.value,
            status=manage_log.OutcomeStatus.SKIPPED,
        )
    elif is_default_pick:
        manage_log.log_outcome(
            "entry found; the default pick",
            status=manage_log.OutcomeStatus.SUCCESS,
        )
        manage_log.log_return(source_answer.strip())
    else:
        manage_log.log_outcome(
            "entry found",
            status=manage_log.OutcomeStatus.SUCCESS,
        )
        manage_log.log_return(source_answer.strip())


def _report_entries(
    *,
    collected_identifiers: collect_identifiers.CollectedIdentifiers,
    scix_search: scix.ScixRecord | source_answers.FailureReasons,
    scix_token: str | None,
    request_pacer: arxiv.RequestPacer,
) -> None:
    """Ask each source for its entry, in the order of the hierarchy; the first entry found is the default pick."""
    default_pick_is_taken = False
    for source in source_answers.Sources:
        manage_log.log_task(
            f"asking {source.value} ({source.position} of {len(source_answers.Sources)})",
            prepend_empty_line=True,
        )
        source_answer = _get_source_answer(
            source=source,
            collected_identifiers=collected_identifiers,
            scix_search=scix_search,
            scix_token=scix_token,
            request_pacer=request_pacer,
        )
        entry_was_found = isinstance(source_answer, str)
        _report_source_answer(
            source_answer=source_answer,
            is_default_pick=entry_was_found and (not default_pick_is_taken),
        )
        if entry_was_found:
            default_pick_is_taken = True
    if not default_pick_is_taken:
        manage_log.log_outcome(
            "no source has an entry for this paper",
            status=manage_log.OutcomeStatus.WARNING,
        )


##
## === COMMAND
##


def lookup(
    *,
    identifier: identifiers.PaperIdentifier | None,
) -> None:
    """Show the BibTeX entry each source holds for one paper, given by its arXiv id or DOI."""
    paper_identifier = _get_paper_identifier(identifier)
    request_pacer = arxiv.RequestPacer(min_seconds_between_requests=arxiv.MIN_SECONDS_BETWEEN_REQUESTS)
    manage_log.log_task("collecting identifiers")
    scix_token = _get_scix_token()
    scix_search = _search_scix(
        paper_identifier=paper_identifier,
        scix_token=scix_token,
    )
    arxiv_record = _fetch_arxiv_record(
        paper_identifier=paper_identifier,
        request_pacer=request_pacer,
    )
    _check_version_exists(
        paper_identifier=paper_identifier,
        arxiv_record=arxiv_record,
    )
    collected_identifiers = _collect_identifiers(
        paper_identifier=paper_identifier,
        scix_search=scix_search,
        arxiv_record=arxiv_record,
    )
    _report_identifiers(collected_identifiers)
    if isinstance(paper_identifier, identifiers.ArxivId):
        _report_journal_version(
            collected_identifiers=collected_identifiers,
            scix_search=scix_search,
            arxiv_record=arxiv_record,
        )
        _report_version(paper_identifier)
    _report_entries(
        collected_identifiers=collected_identifiers,
        scix_search=scix_search,
        scix_token=scix_token,
        request_pacer=request_pacer,
    )


## } MODULE
