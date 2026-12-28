"""Tests of build_dat.py. Run: python tools/tests/test_build_dat.py"""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import build_dat  # noqa: E402

EXEMPLAR = (
    "EQZT1###\r\n"
    "ParentCohort=Key:{0x%08X,0x%08X,0x%08X}\r\n"
    "PropCount=0x00000001\r\n"
    '0x00000010:{"Exemplar Type"}=Uint32:0:{0x00000002}\r\n'
)


def header(binary):
    """(file id, parent T, G, I, property count) of a binary exemplar or cohort."""
    return (binary[:8],) + struct.unpack_from("<4I", binary, 8)


class ParentCohortTests(unittest.TestCase):
    def test_text_order_is_group_instance_type(self):
        # Text exemplars list the parent cohort as {Group, Instance, Type}; the binary header stores Type, Group,
        # Instance. SimCity 4.exe 1.1.641: the text reader 0x0067DFD0 stores the values after "Key:{" in key+4,
        # key+8, key+0 of a cGZPersistResourceKey {type, group, instance}; the writer 0x0067C590 prints
        # "%s=Key:{0x%08x,0x%08x,0x%08x}" with key+4, key+8, key+0.
        group, instance, cohort_type = 0x11111111, 0x22222222, 0x05342861
        binary = build_dat.encode_exemplar(EXEMPLAR % (group, instance, cohort_type), "test")
        self.assertEqual(header(binary), (b"EQZB1###", cohort_type, group, instance, 1))

    def test_spaces_and_lower_case_hex(self):
        text = EXEMPLAR.replace("{0x%08X,0x%08X,0x%08X}", "{ 0x%08x , 0x%08x , 0x%08x }") % (0xAA, 0xBB, 0xCC)
        self.assertEqual(header(build_dat.encode_exemplar(text, "test"))[1:4], (0xCC, 0xAA, 0xBB))

    def test_no_parent_stays_zero(self):
        binary = build_dat.encode_exemplar(EXEMPLAR % (0, 0, 0), "test")
        self.assertEqual(header(binary), (b"EQZB1###", 0, 0, 0, 1))

    def test_cohort_header(self):
        text = (EXEMPLAR % (0, 0, 0)).replace("EQZT", "CQZT")
        self.assertEqual(build_dat.encode_exemplar(text, "test")[:8], b"CQZB1###")

    def test_wrong_value_count_fails(self):
        text = EXEMPLAR.replace("{0x%08X,0x%08X,0x%08X}", "{0x%08X,0x%08X}") % (1, 2)
        with self.assertRaises(build_dat.BuildError):
            build_dat.encode_exemplar(text, "test")


if __name__ == "__main__":
    unittest.main()
