> **Not a Bitter Security product.** This repository is an experimental community-energy and civilization-tools project. It is not part of [bittersecurity.com](https://bittersecurity.com/), Decepticon, or the security research line. Do not treat it as a company offering.

Inspired by [**YC RFS Winter 2027**](https://www.ycombinator.com/rfs).

https://github.com/user-attachments/assets/597f1a15-ba4d-432c-9776-ddffb4d9139c

> **ME:** Come up with one idea that satisfies all 11 requests
> in YC RFS Winter 2027. It doesn't even have to be possible.
>
> **AI:** GaaS (God as a Service).

# GaaS — God as a Service

> **Make Humanity Godlike.**
>
> An open-source experiment to make civilization programmable.

**We don't replace humanity with AI. We give humanity the tools to create worlds.**

## The origin: 11 requests, one absurd idea

Inspired by [**Y Combinator Requests for Startups — Winter 2027**](https://www.ycombinator.com/rfs), we asked an AI:

> "Come up with a single startup idea that satisfies every request in YC RFS Winter 2027. It doesn't even have to be possible."

The first answer was **Civilization-as-a-Service (CaaS)**: what if a startup could build a civilization, including energy, robots, government, finance, intelligence, and even orbital infrastructure?

Then we asked: what if creating a civilization were only one capability of a broader system? Thus **GaaS — God as a Service** was born. The human is the creator; AI is the instrument. We replaced the CaaS product label with **CivilizationAPI**, a common interface for the building blocks of civilization.

## An unreasonable vision. A concrete first step.

**Make Humanity Godlike.** The human is the creator; AI is the instrument. GaaS imagines bringing intelligence and resources together to turn human imagination into reality.

The ambition is civilization-scale. The first milestone is an offline community-energy demo with explicit permissions, human approval, and evidence for every outcome.

*First, let's make the tests pass.*

## Offline community-energy demo

The repository includes a local, simulation-only CLI requiring Python 3. No packages,
network service, real energy measurements, or physical systems are involved. From
the repository root:

```sh
python3 -m gaas plan examples/community.json > plan.json
# Inspect plan.json and its policy before consenting.
python3 -m gaas approve plan.json --by "Alice" --consent "I consent to simulate this plan" > approval.json
python3 -m gaas simulate plan.json approval.json > evidence.json
python3 -m gaas replay evidence.json
```

The example allocates 90 kWh: 30 to the clinic, 30 to the school and 30 to
homes, leaving 40 kWh of demand unmet and 10 kWh of supply unused. Inputs are
whole non-negative kWh for a single modeled period. Lower numeric priority is
served first; consumer IDs break ties lexicographically. Each consumer receives
up to its demand until supply or the policy's total allocation cap is exhausted.
There is no fairness, storage, grid physics, or time-series model.

The scenario must explicitly set `allow_simulation` to `true` and a
`max_allocation_kwh` limit. Planning remains available when simulation is
disallowed, but approval and simulation are refused. Approval records the named
person's exact consent and a SHA-256 digest of the complete plan; changing the
plan requires a new approval. Evidence includes the plan, approval, per-consumer
results and totals. Replay recomputes them and checks the entire record; it does
not execute external actions.

These local JSON files are inspectable, not signed or access-controlled. Anyone
who can edit them can fabricate an approval or replace a whole evidence record;
the digest detects mismatches, not identity or authenticity. Keep the records
and any trusted reference hashes separately if provenance matters.

## Three layers

- **GaaS:** The platform that translates human intent into verifiable outcomes.
- **CivilizationAPI:** The public, versioned protocol for resources, capabilities, actors, permissions, actions, and evidence.
- **Civilization Runtime:** The engine for planning, scheduling, simulation, approvals, adapters, observability, and verification.

GaaS does not need to own every model, robot, cloud, or financial institution. It can compose existing capabilities with explicit permissions.

## YC RFS Winter 2027 bingo

The prompts: [YC Requests for Startups — Winter 2027](https://www.ycombinator.com/rfs). The responses below are our speculative interpretation.

| RFS theme | Our wildly ambitious answer |
| --- | --- |
| Abundant space access | Treat orbital infrastructure as programmable resources |
| $15-an-hour expert | Give ordinary people expert-level agent capabilities |
| Robots Made in America | Connect robotics and manufacturing supply chains |
| LLMs That Write Well | Compose specialized communication models |
| Plaid for Government Benefits | Consent-based identity and eligibility attestations |
| Wall Street for the Physical Buildout | Finance and contracts for physical assets |
| Vertical Foundation Models | Domain-specific intelligence interfaces |
| AI for City Hall | Model permits, services and institutions |
| Data Center Supply Chain | Model compute, energy and cooling constraints |
| AI for the Air-Gapped Economy | Local-first, offline deployment |
| Own Your Intelligence | Bring-your-own-model and organizational learning |

**Bingo: 11/11 themes referenced. Production-ready implementations: 0/11.** The offline energy demo is a simulation, not a production implementation.

## CivilizationAPI primitives

| Type | Purpose |
| --- | --- |
| `Entity` | Human, agent, organization, robot, institution |
| `Resource` | Compute, energy, capital, materials, land, time |
| `Capability` | An available, scoped operation |
| `Intent` | Human goal, values, constraints |
| `Policy` | Authority, permissions, limits, safeguards |
| `Contract` | Commitments and obligations |
| `Action` | Proposed, approved, running or completed operation |
| `Evidence` | Traceable record and verification of outcomes |

The API should use explicit schemas, versioning, capability discovery, delegated authorization, provenance, auditability and domain-specific adapters.

## Imaginary SDK (not implemented)

```python
from gaas import God

god = God(mode="simulation")
civilization = god.create(
    type="civilization",
    location="Mars",
    population=1_000_000,
    principles=["freedom", "sustainability"],
)
plan = civilization.plan()
report = plan.simulate()
plan.request_approval()
```

## Open-source roadmap

**Phase 0 — Manifesto & RFC:** publish the vision, minimal schemas and architectural boundaries.

**Phase 1 — Simulation-only MVP:** implement Intent, Entity, Resource, Capability, Policy, Action, Evidence; deterministic mock adapters; policy enforcement; approval gates; trace/replay. Demonstrate planning an energy system for a simulated small community.

**Phase 2 — Interoperability:** versioned schemas, capability discovery, adapter SDK, event streams, persistence and evaluations.

**Phase 3 — Opt-in connectors:** controlled integrations with existing infrastructure, subject to authorization, security, regulation and human oversight.

**Phase ∞ — Civilization:** First, let's make the tests pass.

## Non-goals

No unrestricted agent authority, autonomous government, real money movement, physical actuation, or deployment to external systems in the first release. No claim that AI is literally omniscient or omnipotent. Human autonomy, consent and accountability are design constraints.

## FAQ

**Is this a joke?** Yes. Also, potentially a useful interoperability research project.

**Is AI the god?** No. Humans define the intent and remain in control.

**Why CivilizationAPI instead of CaaS?** Because it's a shared interface, not a single subscription product.

**Can I create Mars with one API call?** Not yet. Please don't file a production incident.

**Is YC affiliated?** No.

---

*God was never a product. Until now.*

[Humanity License](LICENSE)
