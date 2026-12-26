# Historical literature collaboration / 历史文献协作入口

**Goal:** collaborators find a specific paper, book, theorem, or missing volume once, record its persistent locator and review state, and submit a small Lean proof. No contributor needs to download or re-index the full corpus. Keep metadata distinct from availability and proof status.

## 1. Find, reuse, or request a missing source

Check [the source registry](../provenance/russian_source_routes.csv), the existing [candidate list](../provenance/discovered_candidates.csv), then search only the relevant official catalog. Search original Cyrillic title, transliterated title, translated title, author, journal, year, volume, issue and page. Match DOI (normalize lowercase), ISSN/ISBN where applicable, or a stable catalog identifier. A translated edition is a separate manifestation linked to the same work; do not deduplicate solely on title. Prefer authoritative metadata; a link does not establish a right to download or redistribute a scan.

When you find it, record one small pointer row in a PR, even if no full text is available. If absent, record the exact attempted catalogs and query/date in [the gap queue](../provenance/historical_gap_queue.csv). Mark `not_found_in_checked_sources` rather than claiming a source is lost. Use `reading_room_only` only with explicit library evidence. A later collaborator checks the queue before searching. Once a locator is found, update the row rather than repeating the search. No bulk scraping or bypassing access restrictions.

## 2. Reproduce the small end-to-end trial

* Work: Poinsot, *Réflexions sur les principes fondamentaux de la théorie des nombres*, JMPA 10 (1845), pp. 1–101. [Official catalog](https://www.numdam.org/item/JMPA_1845_1_10__1_0/). Printed page 21, PDF page 22, Article III §14. It cites Euler's Petersburg publications of 1760/1761; those original editions are separate follow-up locators.
* On-demand scan: 4,248,950 bytes, SHA-256 `fae80965d30ea0f1d02d13cb66575b4edef42a015ea107d9cf5fcd1278f8679d`. Retrieved from the official source on 2026-12-26 in a cloud workspace only. Source versions may change; record a fresh digest rather than relying on this receipt blindly.
* Render a single page using `pdftoppm -f 22 -l 22 -r 300 -png -singlefile poinsot1845.pdf poinsot-p21`. Render digest `f272379fea3d1f4b5287e4838139773d726433df4a80ac34c52894c2dda4d582`; exact output may depend on Poppler version.
* Actual French text OCR ran with Tesseract and the `fra` fast model, `--psm 6`. Draft digest `165ee8714751d5527b2579dcaacff7e9e2af65dd690559e65caab22b1a1fe66a`. **OCR is not formula proof:** the engine misread the exponent/count symbol and some numerals. AI visual cross-check of the original page reconstructed the formula and coprimality condition; independent human review is still pending. No full text, raw scan, or OCR text goes into GitHub.
* Modern natural-number statement: for N > 1 and gcd(x,N)=1, x^φ(N)≡1 (mod N). [Lean draft with proof](../MPCStatements/Historical/Poinsot1845.lean) uses the actual Mathlib v4.36.0 theorem `Nat.ModEq.pow_totient`. This is a known theorem, not new mathematics. The draft stays in MPCStatements until independent source review.
* Checkout the branch and run `lake build MPCStatements`, or inspect the PR's GitHub Actions run. The file prints its axiom dependencies. Passing Lean checks the modern statement, not the historical transcription.

## 3. Collaborate without a full index

Fork this public repository; add or update a pointer / gap row, submit a PR, and attach a precise edition/page reference and review notes. Use the existing [CONTRIBUTING](../CONTRIBUTING.md) and `MPCProofs` source gate + Lean CI for an independently source-reviewed theorem. Record the CI run URL, checked commit and axiom result. Source-rights review and mathematical proof verification are separate. Public repo contains pointers and code only. Raw/full OCR stays private or on the original legal host; don't post it as a public Actions artifact.

Useful status fields: `locator_verified`, `metadata_candidate`, `open_copy_verified`, `license_unknown`, `not_found_in_checked_sources`, `reading_room_only`, `human_verified_statement`, `lean_verified`. Do not upgrade one status merely because another is true.

## 4. Scope and stopping rule

The registry is an initial lookup map, not an assertion of comprehensive Russian coverage. The first sample tests source retrieval, text OCR and human/AI review separation, Lean statement build and public PR. No full storage migration, bulk data processing, or full-corpus download is required for this pilot. The broader archive and separately maintained institutional catalogs can be linked on demand.
