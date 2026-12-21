# 04-publish

Turns a checked listing into live listings, confirmed and recorded.

## Inputs

| Source | File/Location | Section/Scope | Why |
|--------|---------------|---------------|-----|
| Listing | `../03-listing/output/[slug]-listing.json` | Full file | What to publish |
| Safety | `../../shared/safety-rules.md` | Full file | Limits |
| eBay | `../../shared/ebay-guide.md` | Full file | Only if publishing there |
| Marketplace | `../../shared/facebook-guide.md` | Full file | Only if publishing there |

Do not load anything else. Do not read other `output/` folders.

## Process

1. Confirm the seller agreed these items, sites and prices.
2. No browser you can control? Hand over the pack from 03-listing, say plainly that nothing is live, and stop.
3. Open both sites and check you can read the page and that the seller is signed in. Do this before asking for a sign-in.
4. Check the seller's existing listings so nothing is posted twice.
5. For each item and site: fill in the form, read it back against the listing file, publish, then see it live. One form at a time on each site.
6. After each live listing run `python3 scripts/seller.py record LISTING.json --site SITE --id ID` from the project root. Marketplace needs no ID.
7. If a site refuses, follow "Stop and report" in the safety rules.
8. Run the Audit, save the report and give the seller the same table.

## Checkpoints

| After Step | Agent Presents | Human Decides |
|------------|----------------|---------------|
| 7 | Any refusal, with the site's exact message and the options | What to do with that item |

## Audit

| Check | Pass Condition |
|-------|----------------|
| Live | Each "live" was seen on the seller's own listings page |
| Price | The live buyer price matches the listing file |
| Cost | No fee, promotion or boost was accepted |
| Records | `python3 scripts/seller.py list` matches what is live |

## Outputs

| Artifact | Location | Format |
|----------|----------|--------|
| Report | `output/[slug]-published.md` | Table: item, price, eBay status and link, Marketplace status, reason if refused |
