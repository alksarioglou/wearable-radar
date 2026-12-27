# Wearable Radar

**What changed for the person wearing the device?**

A reusable AI research skill for tracking voice-first rings and hands-free assistants. A browsing agent checks primary sources. A small Python CLI compares the evidence and produces a Markdown brief you can audit.

[Research instructions](SKILL.md) · [Comparison engine](radar.py) · [Test suite](test_radar.py)

## Try it in 30 seconds

Python 3.10+ · Standard library only · Offline demo

```sh
git clone https://github.com/alksarioglou/wearable-radar.git
cd wearable-radar
python3 radar.py baseline.json current.json
python3 -m unittest -v
```

The included snapshots describe a **fictional** ring. All links point to example.org.

| Observation | Yesterday | Today | Interpretation |
| --- | --- | --- | --- |
| US retail price | USD 149 | USD 129 | USD 20 decrease |
| US voice reminders | Beta | Shipping | Still requires a paired phone |
| GB voice reminders | Beta | Beta | Suppressed |
| GB retail price | GBP 149 | No evidence | Coverage gap |

**Product question** · What happens when a user dictates a reminder out of Bluetooth range? Run ten disconnected trials and count saved reminders, explicit failures and silent losses.

## Run a live review

Give a browsing agent [SKILL.md](SKILL.md), the comparison script and a watchlist. Run manually or schedule the instruction in your own agent environment.

> Check the products on my watchlist in the US and GB. Compare against the last verified snapshot. Prioritize changes to what a user can finish by voice without touching a phone. Cite both observations and propose one experiment for each material change.

The agent handles research and interpretation. The CLI runs locally, reads two files and writes Markdown to stdout. It never fetches URLs or calls a model.

## Evidence contract

Each snapshot is a JSON array. See [baseline.json](baseline.json) and [current.json](current.json) for a complete pair.

| Field | Meaning |
| --- | --- |
| `product`, `market`, `feature` | Stable, unique key within a snapshot |
| `status` | `announced`, `beta`, `shipping` or `withdrawn` |
| `value` | Canonical fact, including currency or dependency where relevant |
| `source` | HTTPS evidence URL for that claim |
| `observed` | Date checked, in YYYY-MM-DD format |

Only status and value changes trigger a diff. Source refreshes stay quiet. Missing keys go into a separate coverage section. A new key means first observed, which may be later than launch. Duplicate keys, malformed rows and older replacement dates fail with exit code 2.

## Limits

The comparator checks structure and compares exact strings. A human or research agent must verify the source, reconcile wording and distinguish a promotion from a permanent price change. Keep model variants, currencies and billing periods consistent between runs.
