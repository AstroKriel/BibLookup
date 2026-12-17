## { U-TEST

##
## === DEPENDENCIES
##

## stdlib
import unittest
from unittest import mock

## third-party
import requests

## local
import saved_responses
from bib_lookup import identifiers, source_answers
from bib_lookup.sources import scix

##
## === HELPERS
##

JSON_TYPE = "application/json"
ARXIV_ID = identifiers.ArxivId(base_id="2006.10256", version=None)
DOI = identifiers.Doi(text="10.1038/s41586-020-2649-2")


def _load_json_response(
    *,
    file_name: str,
    status_code: int,
) -> requests.Response:
    return saved_responses.load_saved_response(
        file_name=file_name,
        status_code=status_code,
        content_type=JSON_TYPE,
    )


##
## === TEST SUITE
##


class TestSearchScix_Found(unittest.TestCase):

    def test_arxiv_id_gives_bibcode_dois_and_arxiv_ids(
        self,
    ) -> None:
        response = _load_json_response(file_name="scix_search_arxiv_identifier.json", status_code=200)
        with mock.patch.object(requests, "get", return_value=response):
            scix_search = scix.search_scix(paper_identifier=ARXIV_ID, token="token")
        self.assertEqual(
            scix_search,
            scix.ScixRecord(
                bibcode="2020Natur.585..357H",
                dois=("10.1038/s41586-020-2649-2", "10.48550/arXiv.2006.10256"),
                arxiv_ids=("2006.10256",),
            ),
        )

    def test_versioned_arxiv_id_is_searched_without_its_version(
        self,
    ) -> None:
        response = _load_json_response(file_name="scix_search_arxiv_identifier.json", status_code=200)
        versioned_arxiv_id = identifiers.ArxivId(base_id="2006.10256", version=2)
        with mock.patch.object(requests, "get", return_value=response) as mocked_get:
            scix.search_scix(paper_identifier=versioned_arxiv_id, token="token")
        self.assertEqual(mocked_get.call_args.kwargs["params"]["q"], 'identifier:"arXiv:2006.10256"')

    def test_doi_is_searched_by_doi(
        self,
    ) -> None:
        response = _load_json_response(file_name="scix_search_doi.json", status_code=200)
        with mock.patch.object(requests, "get", return_value=response) as mocked_get:
            scix_search = scix.search_scix(paper_identifier=DOI, token="token")
        self.assertEqual(mocked_get.call_args.kwargs["params"]["q"], 'doi:"10.1038/s41586-020-2649-2"')
        self.assertIsInstance(scix_search, scix.ScixRecord)


class TestSearchScix_Failures(unittest.TestCase):

    def test_no_documents_is_not_found(
        self,
    ) -> None:
        response = _load_json_response(file_name="scix_search_not_found.json", status_code=200)
        with mock.patch.object(requests, "get", return_value=response):
            scix_search = scix.search_scix(paper_identifier=DOI, token="token")
        self.assertIs(scix_search, source_answers.FailureReasons.NOT_FOUND)

    def test_bad_token_is_token_rejected(
        self,
    ) -> None:
        response = _load_json_response(file_name="scix_bad_token.json", status_code=401)
        with mock.patch.object(requests, "get", return_value=response):
            scix_search = scix.search_scix(paper_identifier=DOI, token="token")
        self.assertIs(scix_search, source_answers.FailureReasons.TOKEN_REJECTED)

    def test_status_429_is_rate_limited(
        self,
    ) -> None:
        response = saved_responses.make_response(content_text="", status_code=429, content_type=JSON_TYPE)
        with mock.patch.object(requests, "get", return_value=response):
            scix_search = scix.search_scix(paper_identifier=DOI, token="token")
        self.assertIs(scix_search, source_answers.FailureReasons.RATE_LIMITED)

    def test_connection_error_is_unreachable(
        self,
    ) -> None:
        with mock.patch.object(requests, "get", side_effect=requests.ConnectionError()):
            scix_search = scix.search_scix(paper_identifier=DOI, token="token")
        self.assertIs(scix_search, source_answers.FailureReasons.UNREACHABLE)


class TestExportScixEntry_Behaviour(unittest.TestCase):

    def test_export_gives_entry(
        self,
    ) -> None:
        response = _load_json_response(file_name="scix_export.json", status_code=200)
        with mock.patch.object(requests, "post", return_value=response) as mocked_post:
            source_answer = scix.export_scix_entry(bibcode="2020Natur.585..357H", token="token")
        self.assertEqual(mocked_post.call_args.kwargs["json"], {"bibcode": ["2020Natur.585..357H"]})
        self.assertIsInstance(source_answer, str)
        self.assertTrue(str(source_answer).startswith("@ARTICLE{2020Natur.585..357H,"))

    def test_empty_export_is_not_found(
        self,
    ) -> None:
        response = saved_responses.make_response(
            content_text='{"msg": "No records found.", "export": ""}',
            status_code=200,
            content_type=JSON_TYPE,
        )
        with mock.patch.object(requests, "post", return_value=response):
            source_answer = scix.export_scix_entry(bibcode="2020Natur.585..357H", token="token")
        self.assertIs(source_answer, source_answers.FailureReasons.NOT_FOUND)


##
## === ENTRY POINT
##

if __name__ == "__main__":
    unittest.main()

## } U-TEST
