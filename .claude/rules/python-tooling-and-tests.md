---
description: Standard-library Python tooling and the unittest suite
paths:
  - "tools/**"
  - "tests/**"
---

# Python tooling and tests

Everything under `tools/` is Python 3 using only the standard library, so that CI and contributors need nothing beyond an interpreter. Keep the validator strict and deterministic: each check emits one clear error that names the offending file, and the tool exits non-zero if any error was recorded. Hyphenated tool filenames are loaded in tests by path, so keep new tools importable without side effects at import time and put their entry point behind a `main()` guarded by `__name__`.

The test suite lives in `tests/` and uses `unittest`, run with `python3 -m unittest discover -s tests -t . -v`. Prefer many small tests that each assert one behaviour. Build throwaway repository trees in a temporary directory with the helpers in `tests/helpers.py` rather than touching the real tree, and patch the module-level `ROOT` of a tool instead of changing the working directory. Every validator rule needs a passing case and a failing case, and a boundary case where the rule has a numeric limit, such as the 500-line cap that must accept exactly 500 lines and reject 501.

Tests of the real repository belong in `tests/test_repo.py`. They guarantee what CI promises about the default branch: the validator passes, manifests are in sync, every plugin is listed in the marketplace and the README, every plugin command is documented, and the Claude and Cursor rule sets are identical in substance. A change that adds a rule, a plugin or a workflow is incomplete until a test covers it.

Run `tools/check.sh` before pushing. It performs the same steps as CI, in the same order, so a green local run predicts a green pipeline.
