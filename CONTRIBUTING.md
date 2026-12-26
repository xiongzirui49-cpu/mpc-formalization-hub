# Contributing

1. Choose a source pointer (DOI, Zbl/JFM, arXiv, IA identifier) and privately retrieve an authorized copy. Never upload third-party scans or OCR transcripts to this public repository or its Actions artifacts.
2. Specify the exact original theorem, edition, page, hypotheses and reviewed transcription. In MPCStatements, use `unchecked`, `human_verified_statement` (only after actual human review), or `template`. A placeholder True is not a theorem transcription.
3. Submit a proof with its source pointer under MPCProofs; add its module to MPCProofs.lean and namespace declarations under MPCProofs. Run `python -m unittest discover -s tests -v`, `python scripts/proof_zone_gate.py`, and `lake build MPCProofs MPCStatements`. CI must also pass transitive axiom audit. Never weaken the statement, use sorry, native_decide, or extra axioms in the proof zone.

Keep bibliographic metadata separate by source license. Do not submit full text, image pages, copyrighted tables, or bulk indexes. Report OCR mismatches rather than silently normalizing them.
