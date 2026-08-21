# Evidence Standards

## Scope

An address, transaction, amount, timing pattern, or graph edge is evidence of
the stated technical fact only. It is not evidence of a natural person,
organization, beneficiary, motive, coordination, or wrongdoing unless that
additional claim has independent direct support.

Each relationship must have one primary evidence class. A result may carry
multiple separate facts, but must not silently promote a weaker fact to a
stronger class.

## Evidence classes

### DIRECT_STRONG

Direct cryptographic or transaction-control evidence:

- the same canonical address;
- a common-input spend;
- a direct owner-directed transfer.

This supports the stated address-level or transaction-level relationship. It
does not by itself identify the human or organization controlling a key.

### DIRECT_TRANSACTIONAL

An explicit transfer between observed addresses:

- direct KAS transfer;
- direct token transfer.

This establishes that the transaction contains the transfer. It does not prove
the sender, recipient, ultimate beneficiary, or common control outside that
transaction.

### INDIRECT

Non-service linkage that is suggestive but not direct:

- common non-service funder;
- non-service proceeds convergence;
- repeated shared consolidation.

This is a lead for further exact-outpoint analysis. It is not common-control
proof and must state corpus limits and alternative explanations.

### SERVICE_LEVEL

Interaction with shared or custodial infrastructure:

- same centralized exchange;
- same exchange consolidator;
- same swap service;
- pooled custodian.

Tracing stops at this boundary by default. This class must include a service
warning and must not be used to cluster customers.

### PROTOCOL_ONLY

An output or interaction required or controlled by protocol rules:

- creator fee;
- protocol fee;
- pool interaction;
- contract-controlled output.

This shows a protocol relationship, not a direct relationship between users or
between a user and a protocol recipient.

### BEHAVIORAL

Similarity in observed activity:

- similar timing;
- similar amount;
- repeated cadence;
- similar strategy.

Behavioral evidence can describe a pattern or nominate a reproducible screen.
It cannot establish common control, coordination, or intent by itself.

### UNRESOLVED

The available public evidence is insufficient, conflicting, incomplete, or
ambiguous. Preserve the facts, uncertainty, and missing data; do not infer a
relationship.

## Required false-attribution warnings

Every study, graph export, and AI-generated summary using relationship evidence
must preserve these warnings:

- Same Kraken consolidator does not mean same owner.
- Same exchange does not mean same customer.
- Same ChangeNOW endpoint does not mean same beneficiary.
- A protocol fee destination does not mean a direct relationship.
- Adjacent trades do not mean the same trader.
- Similar trade size does not mean the same operator.
- Similar timing does not mean coordination.
- Public-market acquisition does not prove independence.
- Separate addresses do not prove separate natural persons.
- Absence of a link does not prove independence.

## Graph rules

Graph nodes represent addresses, protocol entities, or services. Graph edges
represent documented transaction, protocol, service, or behavioral facts.
Every edge must include `relationship_type`, `evidence_strength`, source
transaction identifiers where applicable, `service_boundary`, and an
`attribution_warning`.

Node proximity, bubble size, edge thickness, color, or repeated appearance
must not imply common ownership. Service-level, protocol-only, behavioral, and
unresolved edges must remain visually and semantically distinct from direct
evidence.

## AI use

AI tools may summarize or transform the recorded evidence, but they must retain
the evidence class, warnings, source references, and limitations. They must not
invent identities, fill missing hops, convert similarity into coordination, or
state an ownership conclusion stronger than the underlying evidence.
