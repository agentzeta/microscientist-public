import unittest
from research_v2.contracts import ValidityContract


class ContractTests(unittest.TestCase):
    def test_correspondence_never_implies_support(self):
        contract = ValidityContract.correspondence_only("c-1", "exact source span", b"packet")
        self.assertEqual(contract.correspondence_status, "matched")
        self.assertEqual(contract.support_status, "not_evaluated")
        self.assertFalse(contract.permits_support_promotion())

    def test_support_requires_named_check(self):
        with self.assertRaises(ValueError):
            ValidityContract("c", "span", "matched", "supports", True, (), (), "0" * 64)

    def test_complete_support_can_be_promoted(self):
        contract = ValidityContract("c", "span", "matched", "supports", True, ("byte_correspondence", "scientific_support"), (), "0" * 64)
        self.assertTrue(contract.permits_support_promotion())


if __name__ == "__main__":
    unittest.main()
