import unittest

import conftest_path  # noqa: F401
import syllabus_lib as lib

POLICY = {"hours_per_lecture_unit": 1.5, "lab_multiplier": 3}


class LibTests(unittest.TestCase):
    def test_guess_code(self):
        self.assertEqual(lib.guess_code("ENG101_Syllabus.md"), "ENG101")
        self.assertEqual(lib.guess_code("eng101-2 syllabus.md"), "ENG101-2")
        self.assertEqual(lib.guess_code("ENG110L_Syllabus.md"), "ENG110L")
        self.assertEqual(lib.guess_code("notes.md"), "")

    def test_code_family(self):
        self.assertEqual(lib.code_family("ENG101-2"), "ENG101")
        self.assertEqual(lib.code_family("ENG110L"), "ENG110L")

    def test_title_gate(self):
        self.assertTrue(lib.titles_match("Intro to  Engineering", "INTRO TO ENGINEERING"))
        self.assertFalse(lib.titles_match("Topics A", "Topics B"))
        self.assertFalse(lib.titles_match("", ""))

    def test_caretaker(self):
        self.assertTrue(lib.caretaker_ok("ENG", "ENG"))
        self.assertFalse(lib.caretaker_ok("ENG/MFG", "ENG"))
        self.assertTrue(lib.caretaker_ok("ENG/MFG", "ENG", include_shared=True))
        self.assertFalse(lib.caretaker_ok("GS", "ENG", include_shared=True))

    def test_hours_rule(self):
        self.assertEqual(lib.generated_hours(3.0, False, POLICY), (4.5, 0.0))
        self.assertEqual(lib.generated_hours(1.0, True, POLICY), (0.0, 4.5))

    def test_lab_detection(self):
        self.assertTrue(lib.is_lab_row({"Code": "ENG110L", "Lec Hrs": "0.00", "Lab Hrs": "3.00"}))
        self.assertFalse(lib.is_lab_row({"Code": "ENG101", "Lec Hrs": "3.00", "Lab Hrs": "0.00"}))

    def test_render_template(self):
        self.assertEqual(lib.render_template("a {{X}} b", {"X": "1"}), "a 1 b")
        with self.assertRaises(KeyError):
            lib.render_template("{{MISSING}}", {})

    def test_latex_escape(self):
        self.assertEqual(lib.latex_escape("R&D 50% #1_a"), r"R\&D 50\% \#1\_a")


if __name__ == "__main__":
    unittest.main()
