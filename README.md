# Financial reconciliation maintenance lab — STARTER

Synthetic data and pre-existing code for a maintenance exercise. This is not a completed solution. The baseline contains known defects and missing features. The supplied tests are starter acceptance tests, not work authored during a recording.

Run `python -m unittest -v` and `python reconcile.py` from this directory. Python 3.10+; no third-party packages required.

Requirements: detect exact amount differences, currency mismatches, missing and unexpected IDs, and duplicate IDs. Preserve diagnostic reporting. Add an optional strict mode that returns a nonzero exit code on discrepancies. Add CI that runs tests on two Python versions and verifies both clean and defective inputs before publishing diagnostic artifacts. Record actual changes separately from starter code. Only use this lab in an assessed task if starter materials and their provenance are permitted.
