# 05-manage

Keeps both sites in step after listing: prices, gaps and sales.

## Inputs

| Source | File/Location | Section/Scope | Why |
|--------|---------------|---------------|-----|
| Request | `../../inbox/` | The seller's message | What to change |
| Safety | `../../shared/safety-rules.md` | Full file | Limits |
| Pricing | `../../shared/pricing-rules.md` | Full file | Only for a price review |
| eBay | `../../shared/ebay-guide.md` | "Change a price" | Only for an eBay change |

Records come from `python3 scripts/seller.py list`, run from the project root. Do not read other `output/` folders.

## Process

1. Read the live listings on each site if you have a browser. The live page beats the records. Correct the records where they differ.
2. **Price change:** change it on every site, read it back, then run `python3 scripts/seller.py reprice SLUG PRICE`.
3. **Both sites:** run `python3 scripts/seller.py gaps`. Send each gap through 03-listing and 04-publish. Leave out items the seller chose to keep on one site.
4. **Sold:** run `python3 scripts/seller.py sold SLUG --site SITE`. It names what must come down or drop in quantity. Do that with the seller's yes, and check it is gone.
5. Run the Audit and save the report.

## Checkpoints

| After Step | Agent Presents | Human Decides |
|------------|----------------|---------------|
| 1 | Suggested price changes in one table | Which to make |

Skip the checkpoint if the seller already named the change.

## Audit

| Check | Pass Condition |
|-------|----------------|
| Match | Both sites show the same buyer price |
| Sold | A sold item is live nowhere |
| Records | Records match the live pages, or are marked unchecked |

## Outputs

| Artifact | Location | Format |
|----------|----------|--------|
| Report | `output/[slug]-update.md` | What changed, where, and what was checked |
