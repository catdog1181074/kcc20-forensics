# Service Boundaries and Attribution Limits

This toolkit traces observable on-chain flows.  It does not identify people,
customer accounts, intent, or off-chain ownership from routing alone.

## Custodial stop rule

When a traced output reaches a publicly labeled exchange, bridge, payment
processor, mixer, hosted wallet, or other service boundary:

1. Record the address, transaction, label source, capture time, and label
   confidence.
2. Classify the edge as a transfer to service infrastructure.
3. Stop customer-level forward attribution at that boundary.
4. Do not treat later service-controlled batching, consolidation, change, or
   withdrawals as actions of the depositing customer.

A service label is evidence about infrastructure, not evidence that two users
share an account or controller.  A missing label is not evidence that a
service was absent.

## Permitted and prohibited conclusions

| Evidence | Permitted statement | Not supported |
|---|---|---|
| Exact spent outpoint | An observed on-chain transfer used this input/output. | Identity or intent of the controller. |
| Direct common-input spend | The addresses were jointly used in this transaction. | That every related address has the same controller. |
| Direct asset transfer | A transfer occurred between observable addresses. | The purpose, beneficiary, or off-chain agreement. |
| Public service label | The flow reached infrastructure carrying that label. | Customer-account identity or shared ownership. |
| Timing, repeated behavior, or proximity | The defined pattern was observed under the stated window. | Coordination, manipulation, or motive. |

## Reporting requirements

Every service-boundary finding must include the boundary rule, label provenance,
analysis cutoff, traversal limits, unresolved alternatives, and the evidence
needed to answer the remaining customer-level question.  Use neutral address
aliases unless a public attribution basis is both necessary and documented.

