from review_rag.reviewer import parse_hunks, build_draft_report
from pathlib import Path


def test_parse_hunks_extracts_added_lines():
    diff = """+++ b/src/app.py
@@ -1,2 +1,3 @@
+def hello():
+    return 42
"""
    hunks = parse_hunks(diff)
    assert len(hunks) == 1
    assert hunks[0].file_path == "src/app.py"
    assert len(hunks[0].added_lines) == 2


def test_docs_only_diff_skips_suggested_tests():
    diff = """+++ b/README.md
@@ -1,1 +1,2 @@
+Added notes
"""
    report = build_draft_report(Path("."), "HEAD~1", "HEAD", diff)
    assert '"suggested_tests": []' in report
