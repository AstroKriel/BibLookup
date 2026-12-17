## { U-TEST

##
## === DEPENDENCIES
##

## stdlib
import time
import unittest
from unittest import mock

## third-party
import requests

## local
import saved_responses
from bib_lookup import identifiers, source_answers
from bib_lookup.sources import arxiv

##
## === HELPERS
##

ATOM_TYPE = "application/atom+xml"
TEXT_TYPE = "text/plain"
ARXIV_ID = identifiers.ArxivId(base_id="2006.10256", version=None)


def _get_unpaced_request_pacer() -> arxiv.RequestPacer:
    return arxiv.RequestPacer(min_seconds_between_requests=0.0)


##
## === TEST SUITE
##


class TestFetchArxivRecord_Behaviour(unittest.TestCase):

    def test_record_gives_journal_doi(
        self,
    ) -> None:
        response = saved_responses.load_saved_response(
            file_name="arxiv_api_found.txt",
            status_code=200,
            content_type=ATOM_TYPE,
        )
        with mock.patch.object(requests, "get", return_value=response):
            arxiv_record = arxiv.fetch_arxiv_record(arxiv_id=ARXIV_ID, request_pacer=_get_unpaced_request_pacer())
        self.assertEqual(arxiv_record, arxiv.ArxivRecord(journal_doi="10.1038/s41586-020-2649-2"))

    def test_versioned_arxiv_id_is_asked_with_its_version(
        self,
    ) -> None:
        response = saved_responses.load_saved_response(
            file_name="arxiv_api_version.txt",
            status_code=200,
            content_type=ATOM_TYPE,
        )
        versioned_arxiv_id = identifiers.ArxivId(base_id="2006.10256", version=1)
        with mock.patch.object(requests, "get", return_value=response) as mocked_get:
            arxiv_record = arxiv.fetch_arxiv_record(
                arxiv_id=versioned_arxiv_id,
                request_pacer=_get_unpaced_request_pacer(),
            )
        self.assertEqual(mocked_get.call_args.kwargs["params"]["id_list"], "2006.10256v1")
        self.assertIsInstance(arxiv_record, arxiv.ArxivRecord)

    def test_empty_feed_is_not_found(
        self,
    ) -> None:
        response = saved_responses.load_saved_response(
            file_name="arxiv_api_not_found.txt",
            status_code=200,
            content_type=ATOM_TYPE,
        )
        with mock.patch.object(requests, "get", return_value=response):
            arxiv_record = arxiv.fetch_arxiv_record(arxiv_id=ARXIV_ID, request_pacer=_get_unpaced_request_pacer())
        self.assertIs(arxiv_record, source_answers.FailureReasons.NOT_FOUND)


class TestFetchArxivEntry_Behaviour(unittest.TestCase):

    def test_entry_is_given_as_sent(
        self,
    ) -> None:
        response = saved_responses.load_saved_response(
            file_name="arxiv_bibtex_found.txt",
            status_code=200,
            content_type=TEXT_TYPE,
        )
        with mock.patch.object(requests, "get", return_value=response):
            source_answer = arxiv.fetch_arxiv_entry(arxiv_id=ARXIV_ID, request_pacer=_get_unpaced_request_pacer())
        self.assertEqual(source_answer, response.text)

    def test_missing_version_and_missing_paper_are_not_found(
        self,
    ) -> None:
        for file_name in ["arxiv_bibtex_missing_version.txt", "arxiv_bibtex_not_found.txt"]:
            response = saved_responses.load_saved_response(
                file_name=file_name,
                status_code=404,
                content_type=TEXT_TYPE,
            )
            with mock.patch.object(requests, "get", return_value=response):
                source_answer = arxiv.fetch_arxiv_entry(
                    arxiv_id=ARXIV_ID,
                    request_pacer=_get_unpaced_request_pacer(),
                )
            self.assertIs(source_answer, source_answers.FailureReasons.NOT_FOUND, file_name)


class TestRequestPacer_Behaviour(unittest.TestCase):

    def test_first_request_does_not_wait(
        self,
    ) -> None:
        request_pacer = arxiv.RequestPacer(min_seconds_between_requests=3.0)
        with mock.patch.object(time, "sleep") as mocked_sleep:
            request_pacer.wait_for_turn()
        mocked_sleep.assert_not_called()

    def test_request_that_comes_too_soon_waits_for_the_rest(
        self,
    ) -> None:
        request_pacer = arxiv.RequestPacer(min_seconds_between_requests=3.0)
        with (
            mock.patch.object(time, "monotonic", side_effect=[10.0, 11.0, 13.0]),
            mock.patch.object(time, "sleep") as mocked_sleep,
        ):
            request_pacer.wait_for_turn()
            request_pacer.wait_for_turn()
        mocked_sleep.assert_called_once_with(2.0)

    def test_request_that_comes_late_does_not_wait(
        self,
    ) -> None:
        request_pacer = arxiv.RequestPacer(min_seconds_between_requests=3.0)
        with (
            mock.patch.object(time, "monotonic", side_effect=[10.0, 20.0, 20.0]),
            mock.patch.object(time, "sleep") as mocked_sleep,
        ):
            request_pacer.wait_for_turn()
            request_pacer.wait_for_turn()
        mocked_sleep.assert_not_called()


##
## === ENTRY POINT
##

if __name__ == "__main__":
    unittest.main()

## } U-TEST
