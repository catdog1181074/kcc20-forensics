# Release validation

Version 0.1.0 was validated on 2026-08-20 using CPython 3.12.3.

- **Tests:** 46 passed in a fresh, non-editable installation.
- **Public fixture:** exact input, output, network-fee, and selected signed-flow
  values reproduced from the frozen public Kaspa transaction fixture.
- **Graph export:** the evidence-aware BubbleMaps-style JSON example validated
  and exported successfully.
- **Privacy and secrets:** path, content, archive/media, and automated secret
  scans found no unresolved sensitive material. Expected transaction IDs,
  outpoints, and fixture SHA-256 values were reviewed as public evidence.
- **Dependencies:** direct runtime licenses were checked as BSD-3-Clause, ISC,
  and MIT, compatible with this project's Apache-2.0 distribution.
- **Data boundary:** no private or raw investigative source data is required to
  build, test, reproduce the frozen example, or export the example graph.

Validation establishes the behavior of the reviewed fixtures and tests. It
does not establish identity, intent, ownership, or completeness beyond the
documented public evidence scope.
