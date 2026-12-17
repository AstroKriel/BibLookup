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
from bib_lookup import source_answers
from bib_lookup.sources import doi_org

##
## === HELPERS
##

BIBTEX_TYPE = "application/x-bibtex"
HTML_TYPE = "text/html"


##
## === TEST SUITE
##


class TestFetchDoiOrgEntry_Found(unittest.TestCase):

    def test_crossref_doi_gives_entry_as_sent(
        self,
    ) -> None:
        response = saved_responses.load_saved_response(
            file_name="doi_org_found.txt",
            status_code=200,
            content_type=BIBTEX_TYPE,
        )
        with mock.patch.object(requests, "get", return_value=response) as mocked_get:
            source_answer = doi_org.fetch_doi_org_entry(doi="10.1038/s41586-020-2649-2")
        self.assertEqual(mocked_get.call_args.kwargs["headers"]["Accept"], BIBTEX_TYPE)
        self.assertEqual(source_answer, response.text)
        self.assertIn("Stéfan", response.text)

    def test_datacite_doi_gives_entry(
        self,
    ) -> None:
        response = saved_responses.load_saved_response(
            file_name="doi_org_preprint.txt",
            status_code=200,
            content_type=f"{BIBTEX_TYPE}; charset=utf-8",
        )
        with mock.patch.object(requests, "get", return_value=response):
            source_answer = doi_org.fetch_doi_org_entry(doi="10.48550/arXiv.2006.10256")
        self.assertEqual(source_answer, response.text)


class TestFetchDoiOrgEntry_Failures(unittest.TestCase):

    def test_status_404_is_not_found(
        self,
    ) -> None:
        response = saved_responses.load_saved_response(
            file_name="doi_org_not_found.txt",
            status_code=404,
            content_type=HTML_TYPE,
        )
        with mock.patch.object(requests, "get", return_value=response):
            source_answer = doi_org.fetch_doi_org_entry(doi="10.9999/no-such-paper")
        self.assertIs(source_answer, source_answers.FailureReasons.NOT_FOUND)

    def test_status_406_is_no_bibtex_served(
        self,
    ) -> None:
        response = saved_responses.load_saved_response(
            file_name="doi_org_no_bibtex.txt",
            status_code=406,
            content_type="application/json",
        )
        with mock.patch.object(requests, "get", return_value=response):
            source_answer = doi_org.fetch_doi_org_entry(doi="10.11501/3179283")
        self.assertIs(source_answer, source_answers.FailureReasons.NO_BIBTEX_SERVED)

    def test_page_instead_of_bibtex_is_no_bibtex_served(
        self,
    ) -> None:
        response = saved_responses.make_response(content_text="<html></html>", status_code=200, content_type=HTML_TYPE)
        with mock.patch.object(requests, "get", return_value=response):
            source_answer = doi_org.fetch_doi_org_entry(doi="10.1038/s41586-020-2649-2")
        self.assertIs(source_answer, source_answers.FailureReasons.NO_BIBTEX_SERVED)

    def test_server_error_is_unreachable(
        self,
    ) -> None:
        response = saved_responses.make_response(content_text="", status_code=503, content_type=HTML_TYPE)
        with mock.patch.object(requests, "get", return_value=response):
            source_answer = doi_org.fetch_doi_org_entry(doi="10.1038/s41586-020-2649-2")
        self.assertIs(source_answer, source_answers.FailureReasons.UNREACHABLE)

    def test_timeout_is_unreachable(
        self,
    ) -> None:
        with mock.patch.object(requests, "get", side_effect=requests.Timeout()):
            source_answer = doi_org.fetch_doi_org_entry(doi="10.1038/s41586-020-2649-2")
        self.assertIs(source_answer, source_answers.FailureReasons.UNREACHABLE)


##
## === ENTRY POINT
##

if __name__ == "__main__":
    unittest.main()

## } U-TEST
