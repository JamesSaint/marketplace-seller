# 01-prepare

Turns photos into priced, checked listings and one table for the seller to approve.

## Inputs

| Source | File/Location | Section/Scope | Why |
|--------|---------------|---------------|-----|
| Photos | `../../inbox/[batch]/` | Every image, or the ones sent in chat | The evidence |
| Seller | `../../shared/seller.local.md` | Full file | Area, payment, postage, preferences |
| Listing rules | `../../shared/listing-rules.md` | Full file | Wording and file format |
| Pricing | `../../shared/pricing-rules.md` | Full file | Evidence and method |
| Safety | `../../shared/safety-rules.md` | Full file | Limits |
| Example | `references/example-listing.json` | Full file | File shape |

Do not load anything else. Do not read other `output/` folders.

## Process

1. Look at every photo and group them by item. Save them in `../../inbox/[batch]/` if you can.
2. Write one `output/[slug]-listing.json` per item. Put what you cannot see under `unsure`. Set `sites` to the seller's usual sites, leaving Vinted off anything that will not be posted.
3. Price each item and put any real sales in `sold_prices`. Leave `agreed` as `false`.
4. From the project root run `python3 scripts/seller.py check FILES`. Fix every error except open questions.
5. Run the Audit, then the checkpoint.
6. Apply the seller's answers, including the sites they chose, empty `unsure`, set `agreed` to `true`, and run `check` again.

## Checkpoints

| After Step | Agent Presents | Human Decides |
|------------|----------------|---------------|
| 5 | The output of `python3 scripts/seller.py table FILES`, with all questions, in one message | Prices, which sites for each item, answers, anything to drop |

Skip it if the seller already gave prices and sites and nothing is unclear.

## Audit

| Check | Pass Condition |
|-------|----------------|
| Count | Every photo belongs to an item, and the item count matches what the seller said |
| Facts | Every claim is visible in a photo or came from the seller |
| Price | Every figure in `sold_prices` is a sale you saw. None seen means `[]` |

## Outputs

| Artifact | Location | Format |
|----------|----------|--------|
| Listing | `output/[slug]-listing.json` | JSON, as in the example |
