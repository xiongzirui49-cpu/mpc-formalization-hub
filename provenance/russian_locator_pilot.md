# Small live Russian/Soviet locator test, 2026-12-26

Two independent channel checks executed from the cloud, without downloading paper full text:

1. [RCSI open ISSN lookup](https://journalrank.rcsi.science/api/record-sources/0005-2310/level) returned HTTP success, record 29475, ISSN 0005-2310, Automation and Remote Control (Russian title: Автоматика и телемеханика). Official [record](https://journalrank.rcsi.science/ru/record-sources/details/29475/). This is a journal-level identity, not an article-level index or open-license certificate.
2. Crossref article lookup using the same inclusive publication date window 1961–1991:
   - [Russian original journal ISSN 0044-4669](https://api.crossref.org/journals/0044-4669/works?filter=from-pub-date:1961-01-01,until-pub-date:1991-12-31&rows=1&select=DOI,title,published): 0 results.
   - [Historical translation serial ISSN 0041-5553](https://api.crossref.org/journals/0041-5553/works?filter=from-pub-date:1961-01-01,until-pub-date:1991-12-31&rows=1&select=DOI,title,published): 5,548 results; one pointer actually returned was [10.1016/0041-5553(82)90004-0](https://doi.org/10.1016/0041-5553(82)90004-0), 1982.
   - [Later serial ISSN 0965-5425](https://api.crossref.org/journals/0965-5425/works?filter=from-pub-date:1961-01-01,until-pub-date:1991-12-31&rows=1&select=DOI,title,published): 0 results.

**Lesson for future locating:** the absence of results under the original ISSN is not the absence of a digital record. Search the predecessor title and historical translation ISSN first, then reconcile volume/pages with the original. Counts are live Crossref records, not necessarily unique papers or openly available texts. No rights or completeness claim is implied. The exact sampled DOI is a reusable pointer; full text and original-edition identity remain unchecked.
