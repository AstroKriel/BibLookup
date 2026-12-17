## { U-TEST

##
## === DEPENDENCIES
##

## stdlib
import unittest

## local
from bib_lookup import identifiers

##
## === TEST SUITE
##


class TestAsPaperIdentifier_Accepted(unittest.TestCase):

    def test_arxiv_id_without_version(
        self,
    ) -> None:
        paper_identifier = identifiers.as_paper_identifier("2006.10256")
        self.assertEqual(paper_identifier, identifiers.ArxivId(base_id="2006.10256", version=None))

    def test_arxiv_id_with_version(
        self,
    ) -> None:
        paper_identifier = identifiers.as_paper_identifier("2006.10256v2")
        self.assertEqual(paper_identifier, identifiers.ArxivId(base_id="2006.10256", version=2))

    def test_old_style_arxiv_ids(
        self,
    ) -> None:
        for arxiv_id_text in ["astro-ph/0601001", "math.GT/0309136", "hep-th/9901001v3", "solv-int/9901001"]:
            paper_identifier = identifiers.as_paper_identifier(arxiv_id_text)
            self.assertIsInstance(paper_identifier, identifiers.ArxivId, arxiv_id_text)
            self.assertEqual(paper_identifier.text, arxiv_id_text)

    def test_doi(
        self,
    ) -> None:
        paper_identifier = identifiers.as_paper_identifier("10.1038/s41586-020-2649-2")
        self.assertEqual(paper_identifier, identifiers.Doi(text="10.1038/s41586-020-2649-2"))

    def test_preprint_doi_is_read_as_its_arxiv_id(
        self,
    ) -> None:
        for preprint_doi_text in ["10.48550/arXiv.2006.10256", "10.48550/ARXIV.2006.10256"]:
            paper_identifier = identifiers.as_paper_identifier(preprint_doi_text)
            self.assertEqual(
                paper_identifier,
                identifiers.ArxivId(base_id="2006.10256", version=None),
                preprint_doi_text,
            )


class TestAsPaperIdentifier_Rejected(unittest.TestCase):

    def test_other_input_is_rejected(
        self,
    ) -> None:
        for text in [
            "https://arxiv.org/abs/2006.10256",
            "arxiv.org/abs/2006.10256",
            "arXiv:2006.10256",
            "https://doi.org/10.1038/s41586-020-2649-2",
            "doi:10.1038/s41586-020-2649-2",
            " 2006.10256",
            "2006.10256v",
            "2006.102",
            "2006.123456",
            "2006.10256.1",
            "２００６.10256",
            "math./0309136",
            "math.gt/0309136",
            "Astro-ph/0601001",
            "astro-ph/060100",
            "10.1038/",
            "10.103/s41586",
            "10.1038/s41586 020",
            "Array programming with NumPy",
            "",
        ]:
            with self.assertRaises(ValueError, msg=text):
                identifiers.as_paper_identifier(text)


class TestCheckIsPreprintDoi_Behaviour(unittest.TestCase):

    def test_preprint_doi_in_either_case(
        self,
    ) -> None:
        self.assertTrue(identifiers.check_is_preprint_doi("10.48550/arXiv.2006.10256"))
        self.assertTrue(identifiers.check_is_preprint_doi("10.48550/ARXIV.2006.10256"))

    def test_journal_doi(
        self,
    ) -> None:
        self.assertFalse(identifiers.check_is_preprint_doi("10.1038/s41586-020-2649-2"))


##
## === ENTRY POINT
##

if __name__ == "__main__":
    unittest.main()

## } U-TEST
