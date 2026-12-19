import unittest
from unittest.mock import patch
from pathlib import Path
from app import profile, analyse


class Tests(unittest.TestCase):
    def test_sample(self):
        r = profile(Path("sample.csv").read_text())
        self.assertEqual([r[k] for k in ("rows","columns","blanks","duplicates")], [8,5,1,1])
        self.assertEqual(r["fields"][3]["total"],2360)
        self.assertAlmostEqual(r["fields"][4]["mean"],725/7)

    def test_csv(self):
        r = profile('\ufeffCity,Cost,Note\n"Delhi, IN",4,"a\nb"\nChennai,8,\n')
        self.assertEqual(r["fields"][1]["median"],6)
        self.assertEqual(r["blanks"],1)

    def test_bad_files(self):
        for source in ["","Total","a,A\n1,2","X,Y\n1","X\n\"unterminated",",\n1,2"]:
            with self.assertRaises(ValueError):
                profile(source)

    def test_invalid_numbers(self):
        self.assertEqual(profile("Value\nNaN\n1")["fields"][0]["kind"],"text")

    @patch("app.configured", return_value=True)
    @patch("app.generate", return_value="Three checks")
    def test_no_raw_categories(self, generate, _):
        r = analyse(dict(csv="Name\nPrivateLabel",online=True))
        self.assertNotIn("PrivateLabel", str(generate.call_args))
        self.assertEqual(r["commentary"],"Three checks")

    @patch("app.generate")
    def test_offline(self, generate):
        analyse(dict(csv="amount\n-20"))
        generate.assert_not_called()
