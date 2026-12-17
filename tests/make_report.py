"""Run the tests and write docs/testing_report.md from the real results."""
import importlib
import subprocess
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, ".")
subprocess.run([sys.executable, "-m", "pytest", "-q", "--junitxml=results.xml"])
lines = ["# Testing report", "", "API calls are mocked; no live API request was tested.", "",
         "| Test case | Expected result | Actual result | Status |", "|---|---|---|---|"]
for case in ET.parse("results.xml").iter("testcase"):
    module = importlib.import_module(case.get("classname"))
    expected = getattr(module, case.get("name").split("[")[0]).__doc__
    failed = case.find("failure") is not None or case.find("error") is not None
    skipped = case.find("skipped") is not None
    actual, result = (("Assertion or runtime error", "Fail") if failed else
                      ("Not run", "Skipped") if skipped else ("As expected", "Pass"))
    name = case.get("name").replace("|", "/")
    lines.append(f"| {name} | {expected} | {actual} | {result} |")
open("docs/testing_report.md", "w").write("\n".join(lines) + "\n")
