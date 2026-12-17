## { U-TEST

##
## === DEPENDENCIES
##

## stdlib
import unittest

## local
from bib_lookup import source_answers

##
## === TEST SUITE
##


class TestSources_Order(unittest.TestCase):

    def test_positions_follow_the_hierarchy(
        self,
    ) -> None:
        self.assertEqual(source_answers.Sources.SCIX.position, 1)
        self.assertEqual(source_answers.Sources.DOI_ORG.position, 2)
        self.assertEqual(source_answers.Sources.ARXIV.position, 3)


class TestFailureReasons_WasAsked(unittest.TestCase):

    def test_only_not_asked_reasons_were_not_asked(
        self,
    ) -> None:
        not_asked_reasons = {
            source_answers.FailureReasons.NO_ACCEPTED_IDENTIFIER,
            source_answers.FailureReasons.NO_SCIX_TOKEN,
        }
        for failure_reason in source_answers.FailureReasons:
            self.assertEqual(failure_reason.was_asked, failure_reason not in not_asked_reasons, failure_reason)


##
## === ENTRY POINT
##

if __name__ == "__main__":
    unittest.main()

## } U-TEST
