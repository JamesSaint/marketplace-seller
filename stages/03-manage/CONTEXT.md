# 03-manage

Keeps every site in step: cross-listing, prices and sales.

## Inputs

| Source | File/Location | Section/Scope | Why |
|--------|---------------|---------------|-----|
| Safety | `../../shared/safety-rules.md` | Full file | Limits |
| Accounts | `../../shared/seller.local.md` | "Accounts" | Only when changing a site: the account to be signed in as |
| Pricing | `../../shared/pricing-rules.md` | Full file | Only for a price check |
| eBay | `../../shared/ebay-guide.md` | "Change a price" | Only for an eBay change |
| Gumtree | `../../shared/gumtree-guide.md` | "Change a price or take an ad down" | Only for a Gumtree change |
| Vinted | `../../shared/vinted-guide.md` | "Change a price or take a listing down" | Only for a Vinted change |

Records come from `python3 scripts/seller.py list`, run from the project root. Do not read other `output/` folders.

## Process

Before changing anything on a site, run the sign-in check in `../02-publish/CONTEXT.md`, step 2. First read the live listings on each site involved, if you have a browser. The live page beats the records: correct them where they differ.

1. **Cross-list.** For "put it on Gumtree too" or similar, first run `python3 scripts/seller.py plan SLUG --sites ebay,facebook,gumtree` with every site it should be on. Then run `python3 scripts/seller.py gaps`. Build each missing listing from the live one, at the same price, then use `../02-publish/CONTEXT.md`. The request is the yes. Leave out items the seller keeps where they are, and Vinted for anything that cannot be posted.
2. **Price check.** Check every item asked about, not a sample. Give one table: item, now, suggested, why. Change nothing until the seller says yes.
3. **Price change.** Change it on every site it is live on, read it back, then run `python3 scripts/seller.py reprice SLUG PRICE`.
4. **Sold.** Run `python3 scripts/seller.py sold SLUG --site SITE`. It says what to take down or reduce. "This sold" is the yes to end the other listing. Check it is gone, then run `python3 scripts/seller.py down SLUG --site SITE`.
5. Run the Audit, save the report and tell the seller what changed.

## Audit

| Check | Pass Condition |
|-------|----------------|
| Match | Every site shows the same buyer price (Vinted: the same item price) |
| Sold | A sold item is live nowhere |
| Records | They match the live pages, or are marked unchecked |

## Outputs

| Artifact | Location | Format |
|----------|----------|--------|
| Report | `output/[batch]-update.md` | What changed, where, and what was checked |
