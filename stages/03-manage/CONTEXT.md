# 03-manage

Keeps both sites in step: cross-listing, prices and sales.

## Inputs

| Source | File/Location | Section/Scope | Why |
|--------|---------------|---------------|-----|
| Safety | `../../shared/safety-rules.md` | Full file | Limits |
| Pricing | `../../shared/pricing-rules.md` | Full file | Only for a price check |
| eBay | `../../shared/ebay-guide.md` | "Change a price" | Only for an eBay change |

Records come from `python3 scripts/seller.py list`, run from the project root. Do not read other `output/` folders.

## Process

First read the live listings on both sites, if you have a browser. The live page beats the records: correct them where they differ.

1. **Both sites.** Run `python3 scripts/seller.py gaps`. Build each missing listing from the live one, at the same price, then use `../02-publish/CONTEXT.md`. The request is the yes. Leave out items the seller keeps on one site.
2. **Price check.** Check every item asked about, not a sample. Give one table: item, now, suggested, why. Change nothing until the seller says yes.
3. **Price change.** Change it on every site it is live on, read it back, then run `python3 scripts/seller.py reprice SLUG PRICE`.
4. **Sold.** Run `python3 scripts/seller.py sold SLUG --site SITE`. It says what to take down or reduce. "This sold" is the yes to end the other listing. Check it is gone, then run `python3 scripts/seller.py down SLUG --site SITE`.
5. Run the Audit, save the report and tell the seller what changed.

## Audit

| Check | Pass Condition |
|-------|----------------|
| Match | Both sites show the same buyer price |
| Sold | A sold item is live nowhere |
| Records | They match the live pages, or are marked unchecked |

## Outputs

| Artifact | Location | Format |
|----------|----------|--------|
| Report | `output/[batch]-update.md` | What changed, where, and what was checked |
