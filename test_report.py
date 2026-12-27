import json
import tempfile
import unittest
from pathlib import Path

from report import render


class ReportTests(unittest.TestCase):
    def test_report_creates_output_parent_directories(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            source=root/"report.json"
            source.write_text(json.dumps({"classification":"fixture-only","summary":{"fixed":{}},"cases":[]}),encoding="utf-8")
            output=root/"nested"/"evidence"/"report.html"
            render([source],output)
            self.assertTrue(output.is_file())
    def test_report_requires_a_recognized_variant(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            source=root/"report.json"
            source.write_text(json.dumps({"classification":"fixture-only","summary":{"unknown":{}},"cases":[]}),encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"no recognized agent variants"):
                render([source],root/"out.html")
    def test_duplicate_variants_cannot_silently_overwrite_metrics(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            payload={"classification":"fixture-only","summary":{"fixed":{}},"cases":[]}
            files=[]
            for index in range(2):
                path=root/f"report-{index}.json"
                path.write_text(json.dumps(payload),encoding="utf-8")
                files.append(path)
            with self.assertRaisesRegex(ValueError,"Duplicate variants"):
                render(files,root/"out.html")


if __name__=="__main__": unittest.main()
