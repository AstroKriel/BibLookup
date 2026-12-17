## { U-TEST

##
## === DEPENDENCIES
##

## stdlib
import unittest

## local
from bib_lookup import (
    collect_identifiers,
    identifiers,
    source_answers,
)
from bib_lookup.sources import arxiv, scix

##
## === HELPERS
##

ARXIV_ID = identifiers.ArxivId(base_id="2006.10256", version=None)
JOURNAL_DOI_TEXT = "10.1038/s41586-020-2649-2"
PREPRINT_DOI_TEXT = "10.48550/arXiv.2006.10256"
SCIX_RECORD = scix.ScixRecord(
    bibcode="2020Natur.585..357H",
    dois=(JOURNAL_DOI_TEXT, PREPRINT_DOI_TEXT),
    arxiv_ids=("2006.10256",),
)
PREPRINT_ONLY_SCIX_RECORD = scix.ScixRecord(
    bibcode="2020arXiv200610256H",
    dois=(PREPRINT_DOI_TEXT,),
    arxiv_ids=("2006.10256",),
)

##
## === TEST SUITE
##


class TestCollectIdentifiers_FromArxivId(unittest.TestCase):

    def test_journal_doi_comes_from_scix_first(
        self,
    ) -> None:
        collected_identifiers = collect_identifiers.collect_identifiers(
            paper_identifier=ARXIV_ID,
            scix_record=SCIX_RECORD,
            arxiv_record=arxiv.ArxivRecord(journal_doi="10.0000/other"),
        )
        self.assertEqual(
            collected_identifiers,
            collect_identifiers.CollectedIdentifiers(
                arxiv_id=collect_identifiers.FoundArxivId(arxiv_id=ARXIV_ID, found_by=None),
                doi=collect_identifiers.FoundDoi(doi=JOURNAL_DOI_TEXT, found_by=source_answers.Sources.SCIX),
                bibcode="2020Natur.585..357H",
            ),
        )

    def test_journal_doi_comes_from_arxiv_without_scix(
        self,
    ) -> None:
        collected_identifiers = collect_identifiers.collect_identifiers(
            paper_identifier=ARXIV_ID,
            scix_record=None,
            arxiv_record=arxiv.ArxivRecord(journal_doi=JOURNAL_DOI_TEXT),
        )
        self.assertEqual(
            collected_identifiers.doi,
            collect_identifiers.FoundDoi(doi=JOURNAL_DOI_TEXT, found_by=source_answers.Sources.ARXIV),
        )
        self.assertIsNone(collected_identifiers.bibcode)

    def test_journal_doi_comes_from_arxiv_when_scix_lists_only_the_preprint_doi(
        self,
    ) -> None:
        collected_identifiers = collect_identifiers.collect_identifiers(
            paper_identifier=ARXIV_ID,
            scix_record=PREPRINT_ONLY_SCIX_RECORD,
            arxiv_record=arxiv.ArxivRecord(journal_doi=JOURNAL_DOI_TEXT),
        )
        self.assertEqual(
            collected_identifiers.doi,
            collect_identifiers.FoundDoi(doi=JOURNAL_DOI_TEXT, found_by=source_answers.Sources.ARXIV),
        )

    def test_preprint_doi_is_never_a_journal_version(
        self,
    ) -> None:
        collected_identifiers = collect_identifiers.collect_identifiers(
            paper_identifier=ARXIV_ID,
            scix_record=PREPRINT_ONLY_SCIX_RECORD,
            arxiv_record=arxiv.ArxivRecord(journal_doi=PREPRINT_DOI_TEXT),
        )
        self.assertIsNone(collected_identifiers.doi)

    def test_no_journal_doi_without_records(
        self,
    ) -> None:
        collected_identifiers = collect_identifiers.collect_identifiers(
            paper_identifier=ARXIV_ID,
            scix_record=None,
            arxiv_record=None,
        )
        self.assertIsNone(collected_identifiers.doi)


class TestCollectIdentifiers_FromDoi(unittest.TestCase):

    def test_arxiv_id_comes_from_scix(
        self,
    ) -> None:
        collected_identifiers = collect_identifiers.collect_identifiers(
            paper_identifier=identifiers.Doi(text=JOURNAL_DOI_TEXT),
            scix_record=SCIX_RECORD,
            arxiv_record=None,
        )
        self.assertEqual(
            collected_identifiers,
            collect_identifiers.CollectedIdentifiers(
                arxiv_id=collect_identifiers.FoundArxivId(arxiv_id=ARXIV_ID, found_by=source_answers.Sources.SCIX),
                doi=collect_identifiers.FoundDoi(doi=JOURNAL_DOI_TEXT, found_by=None),
                bibcode="2020Natur.585..357H",
            ),
        )

    def test_no_arxiv_id_without_scix(
        self,
    ) -> None:
        collected_identifiers = collect_identifiers.collect_identifiers(
            paper_identifier=identifiers.Doi(text=JOURNAL_DOI_TEXT),
            scix_record=None,
            arxiv_record=None,
        )
        self.assertIsNone(collected_identifiers.arxiv_id)


##
## === ENTRY POINT
##

if __name__ == "__main__":
    unittest.main()

## } U-TEST
