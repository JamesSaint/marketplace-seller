# 02-publish

Turns agreed listings into live ones, seen and recorded.

## Inputs

| Source | File/Location | Section/Scope | Why |
|--------|---------------|---------------|-----|
| Listings | `../01-prepare/output/[slug]-listing.json` | Full file | What to publish |
| Safety | `../../shared/safety-rules.md` | Full file | Limits |
| eBay | `../../shared/ebay-guide.md` | Full file | Only if publishing there |
| Marketplace | `../../shared/facebook-guide.md` | Full file | Only if publishing there |

Do not load anything else. Do not read other `output/` folders.

## Process

1. No browser you can control? Run `python3 scripts/seller.py pack FILES`, hand over the text, say nothing is live, and stop.
2. Open both sites. Check you can read the pages and the seller is signed in. If not, ask once for both.
3. Look through the live listings so nothing goes up twice.
4. Work through the items, one form at a time on each site: fill in, read back against the file, publish, see it live.
5. After each one run `python3 scripts/seller.py record FILE --site SITE --id ID`. Marketplace needs no ID.
6. Refused? Keep the exact message, move to the next item, and put it to the seller at the end.
7. Run the Audit, save the report and give the seller its table.

## Checkpoints

| After Step | Agent Presents | Human Decides |
|------------|----------------|---------------|
| 7 | Refused items only: the reason and one recommendation | What to do with them |

## Audit

| Check | Pass Condition |
|-------|----------------|
| Live | Each "live" was seen on the seller's own listings page |
| Price | The live buyer price matches the file |
| Cost | No fee, promotion or boost was accepted |

## Outputs

| Artifact | Location | Format |
|----------|----------|--------|
| Report | `output/[batch]-published.md` | Table: item, price, eBay link or reason, Marketplace |
