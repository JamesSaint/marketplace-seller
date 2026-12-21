# 03-listing

Turns facts and an agreed price into a checked listing file and paste-ready text.

## Inputs

| Source | File/Location | Section/Scope | Why |
|--------|---------------|---------------|-----|
| Facts | `../01-intake/output/[slug]-facts.md` | Full file | The only source of claims |
| Price | `../02-price/output/[slug]-price.md` | Agreed price | What to charge |
| Listing rules | `../../shared/listing-rules.md` | Full file | Wording and file format |
| Seller | `../../shared/seller.local.md` | Full file | Area, payment, postage |
| Safety | `../../shared/safety-rules.md` | Full file | Limits |
| Example | `references/example-listing.json` | Full file | File shape |

Do not load anything else. Do not read other `output/` folders.

## Process

1. Write `output/[slug]-listing.json`.
2. From the project root run `python3 scripts/seller.py check stages/03-listing/output/[slug]-listing.json`. Fix every error and read every warning.
3. Run the same command with `pack` in place of `check`. Save the result as `output/[slug]-pack.md`.
4. Run the Audit. Revise until it passes.
5. Do the checkpoint if it applies.

Without command access, check the file by hand against "Listing file" in the listing rules.

## Checkpoints

| After Step | Agent Presents | Human Decides |
|------------|----------------|---------------|
| 5 | The pack | Approve or change it |

If the seller has already said to list these items at agreed prices, go straight to 04-publish.

## Audit

| Check | Pass Condition |
|-------|----------------|
| Script | `check` reports no errors |
| Facts | Every claim is in the facts file |
| Match | Same price, condition and flaws on both sites |

## Outputs

| Artifact | Location | Format |
|----------|----------|--------|
| Listing | `output/[slug]-listing.json` | JSON, as in the example |
| Pack | `output/[slug]-pack.md` | Paste-ready text per site |
