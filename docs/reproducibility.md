# Reproducibility and Evidence Handling

Reproducibility means that a reviewer can regenerate a stated result from the
same public inputs, code revision, configuration, and analysis cutoff.  It
does not mean that live services will return the same response indefinitely.

## Evidence classes

| Class | Public-release treatment |
|---|---|
| Public source reference | Record canonical URL or transaction identifier, retrieval time, and the claim it supports. |
| Frozen public fixture | Retain only the minimum reviewed payload needed for a deterministic test; record source, retrieval time, byte hash, and license/provenance. |
| Derived output | Record input fixture/source identifiers, code revision, configuration, command, and output hash. |
| Live result | Record the retrieval window and endpoint semantics; label it time-bounded and non-deterministic unless frozen. |

## Hash semantics

A hash identifies exact bytes, not truth, completeness, provenance, or
independent availability.  State precisely what was hashed:

- For a retained response body, hash the decompressed response payload when
  the manifest represents that payload.
- For a compressed artifact retained by design, separately identify the
  compressed bytes and the decompressed content if both matter.
- Do not use a hash as a substitute for validating source identity, schema,
  transaction decoding, or chain finality.

## Minimum result record

Each published study or fixture-backed result must state:

1. question and claim boundary;
2. public inputs and their evidence class;
3. capture times and analysis cutoff;
4. code revision and configuration;
5. exact reproduction command;
6. validation checks and output hashes; and
7. known omissions, service limits, and alternative explanations.

Fixtures must be small, deterministic, public, and independently reviewed.
Do not publish raw browser/session captures, credentials, private
correspondence, or oversized response archives merely to make a result
reproducible.

## Capture safety

Capture tools are intended for public, unauthenticated evidence endpoints. Do
not put API keys, authentication tokens, private URLs, session credentials, or
other secrets in capture URLs or query parameters. Review generated evidence
bodies and manifests before sharing them because source URLs and response
metadata may contain information that is inappropriate for publication.
