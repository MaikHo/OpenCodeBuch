# 8. Small Steps: Spec → Plan → Step

A **spec** defines what will be observably different and what must remain unchanged. A **plan** proposes how to achieve and verify that target. A **step** has a bounded scope and a concrete check. “Clean up the architecture, modernize data access, and improve the UI” is not a step; it is several decisions without a shared acceptance test.

## A small change, an important distinction

For a clear small fix, the goal, non-goals, allowed paths, and one step in `.project/work.md` can be enough. No extra document and no automatic chain. That single step still gets a read-only preview and human approval in the same session.

For larger work, keep **two distinct decisions about the work**:

1. **Accept the spec:** Confirm the problem, observable goal, explicitly unchanged properties, and acceptance criteria. The human records the accepted spec in the work record. This does not yet approve an architecture, code change, or step.
2. **Accept the plan:** Against the accepted spec, decide on bounded steps, each with an ID, paths, dependencies, and a check. The human records the accepted plan. An accepted plan still does not authorize implementation. `/arbeit-plan` only produces a draft; separate acceptance is a workflow agreement, not an automatically enforced confirmation screen.

If the goal or non-goals change, revisit the spec. If only the proposed approach changes, revisit the plan. Human approval then applies to exactly one separately reviewed step.

## Worked mini-fixture: a blank line in an import

**Spec:** Warn on empty records and skip them; retain the order of valid records. No public interface or database changes.

**Plan:** T-001 adds a regression test and reproduces the agreed failure on the baseline. T-002 adds a guard after the failure is established. T-003 is a possible separate user-facing note if the product decision calls for one. The T-001 test does not “pass” because it shows an error: the deliberately negative check is useful only when it reproduces **the specific** behavior agreed upon.

In an empty test directory, create these two files:

```python
# importer.py — baseline
def import_rows(rows, warn):
    return [row.strip() for row in rows]
```

```python
# test_importer.py
import unittest

from importer import import_rows


class ImportRowsTest(unittest.TestCase):
    def test_skip_blank_and_preserve_order(self):
        warnings = []
        actual = import_rows([" alpha ", "  ", " beta "], warnings.append)
        self.assertEqual((actual, len(warnings)), (["alpha", "beta"], 1))
```

Before T-002, run `python3 -m unittest -v` yourself. In the verified run the output was `["alpha", "", "beta"]` with no warning, and the test failed as expected (exit 1). Record that as a reproduced regression for T-001, not a passing importer test. The next work-record entries can look like this:

| Step ID | Change and scope | Expected verification | Status and evidence immediately before T-002 |
|---|---|---|---|
| T-001 | `test_importer.py`: isolate the baseline failure | Reproduce the failure in exactly this fixture | `verified`: agreed negative result, exit 1; not a passing importer test |
| T-002 | Only `importer.py`: skip blank lines and warn | `python3 -m unittest -v`: both valid values in order, one warning | `planned`; T-002 check not run |

Record the spec, plan, and allowed paths in `.project/work.md` first. In OpenCode, **`/arbeit-step T-002`** should produce a read-only preview from the record. Only if the paths and check are correct can the human enter **`/arbeit-ausfuehren T-002`** in the same session and individually approve an appropriate tool request for `importer.py`. The expected functional change is:

```python
def import_rows(rows, warn):
    result = []
    for row in rows:
        value = row.strip()
        if not value:
            warn("empty record")
            continue
        result.append(value)
    return result
```

Inspect the diff and rerun the test **as a human**. In the manual fixture run, one test then passed (exit 0). Record that result against the checked state; if you have not actually run it, your status remains `not_run`. The execution agent has no shell and does not write verification into the work record. Then **STOP**, even if another step is ready. [Evidence and limitations](../maintainer/book-review-00-08.md): the Python fixture was executed; the OpenCode TUI sequence in this chapter was not.
