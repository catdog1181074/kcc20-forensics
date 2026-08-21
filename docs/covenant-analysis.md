# Covenant and KCC20 analysis

KCC20 token state and market covenant state are decoded as observed integer
fields. Unknown owner-type codes and flags remain unresolved rather than being
assigned a convenient label.

## Linked-state rule

A pool history is ordered by the spent-state transaction creating the next
state—not by API response order or timestamps. The decoder rejects duplicate
creators, missing links, cycles, forks, disconnected nodes, and disagreement
between an encoded KAS reserve and its outpoint value.

Reserve direction is descriptive:

- KAS rises and token reserve falls: `buy`;
- KAS falls and token reserve rises: `sell`;
- otherwise: `non_trade`;
- a live state without revealed token reserve: `unresolved`.

This classifies a state transition. It does not identify the trader; attribution
requires raw signed transaction flows.

## Protocol profiles

Covenant layouts and scale factors are versioned protocol facts, not universal
KCC20 assumptions. A new profile requires public source references, known-good
vectors, malformed-input tests, and an explicit cutoff/version.

