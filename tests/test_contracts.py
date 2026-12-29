import unittest
from research_v2.contracts import ValidityContract


class ContractTests(unittest.TestCase):
    def test_correspondence_never_implies_support(self):
        contract = ValidityContract.correspondence_only("c-1", "exact source span", b"packet with exact source span")
        self.assertEqual(contract.correspondence_status, "matched")
        self.assertEqual(contract.support_status, "not_evaluated")
        self.assertFalse(contract.permits_support_promotion())

    def test_support_requires_named_check(self):
        with self.assertRaises(ValueError):
            ValidityContract("c", "span", "matched", "supports", True, (), (), "0" * 64)

    def test_complete_support_can_be_promoted(self):
        contract = ValidityContract("c", "span", "matched", "supports", True, ("byte_correspondence", "scientific_support"), (), "0" * 64)
        self.assertTrue(contract.permits_support_promotion())

    def make(self, **change):
        fields = dict(claim_id="c", source_span="span", correspondence_status="matched", support_status="supports",
                      scope_complete=True, checks_performed=("byte_correspondence", "scientific_support"),
                      checks_not_performed=(), provenance_hash="0" * 64)
        return ValidityContract(**{**fields, **change})

    def test_promotion_requires_matched_correspondence(self):
        for status in ("not_matched", "not_checked"):
            contract = self.make(source_span=None, correspondence_status=status)
            self.assertFalse(contract.permits_support_promotion())

    def test_promotion_requires_byte_correspondence_check(self):
        self.assertFalse(self.make(checks_performed=("scientific_support",)).permits_support_promotion())

    def test_matched_requires_nonblank_span(self):
        for span in (None, "", " \n\t"):
            with self.assertRaises(ValueError):
                self.make(source_span=span)

    def test_span_must_occur_in_source(self):
        for span in ("never appears", "", " "):
            with self.assertRaises(ValueError):
                ValidityContract.correspondence_only("c", span, b"packet bytes")

    def test_check_cannot_be_performed_and_not_performed(self):
        with self.assertRaises(ValueError):
            self.make(checks_not_performed=("scientific_support",))

    def test_checks_cannot_repeat(self):
        for change in (dict(checks_performed=("byte_correspondence", "scientific_support", "scientific_support")),
                       dict(checks_not_performed=("replication", "replication"))):
            with self.assertRaises(ValueError):
                self.make(**change)

    def test_source_must_be_bytes(self):
        for source in ("packet bytes", None, 7, ["packet"]):
            with self.assertRaises(ValueError):
                ValidityContract.correspondence_only("c", "packet", source)

    def test_malformed_fields_fail_closed(self):
        for change in (dict(scope_complete="no"), dict(scope_complete=1), dict(correspondence_status="MATCHED"),
                       dict(support_status="support"), dict(checks_performed="scientific_support"),
                       dict(checks_performed=("byte_correspondence", "scientific_support", "")), dict(claim_id=" ")):
            with self.assertRaises(ValueError):
                self.make(**change)


if __name__ == "__main__":
    unittest.main()
