# Dependency license audit

The package imports three direct runtime dependencies and does not vendor their
source or binary distributions. The release environment resolved the following
versions on 2026-08-20:

| Dependency | Resolved version | Declared license |
|---|---:|---|
| `httpx` | 0.28.1 | BSD-3-Clause |
| `kaspa` | 2.0.1 | ISC |
| `typer` | 0.27.1 | MIT |

The optional test dependency resolved to `pytest` 8.4.2 under the MIT license.
These permissive licenses are compatible with distribution of the newly
authored package under Apache-2.0. Dependency wheels retain their own license
files when installed; no third-party implementation is copied into this source
tree.

This table records one validated resolution, not a lockfile. Recheck installed
metadata before each release because the declared version ranges permit later
compatible releases.
