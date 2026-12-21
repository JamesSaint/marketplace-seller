# 02-price

Turns item facts into a price the seller has agreed.

## Inputs

| Source | File/Location | Section/Scope | Why |
|--------|---------------|---------------|-----|
| Previous stage | `../01-intake/output/[slug]-facts.md` | Full file | What is being priced |
| Pricing | `../../shared/pricing-rules.md` | Full file | Evidence and method |
| Safety | `../../shared/safety-rules.md` | Full file | Limits |

Do not load anything else. Do not read other `output/` folders.

## Process

1. Find matching sold prices. Without web access, ask the seller for them or label the price a judgement.
2. Write each sale with its price, date if shown, and link.
3. Run `python3 scripts/seller.py price` with the sold prices, from the project root.
4. Recommend one price per item, with the confidence level.
5. Run the Audit. Revise until it passes.
6. Do the checkpoint, then save to `output/` with the agreed price.

## Checkpoints

| After Step | Agent Presents | Human Decides |
|------------|----------------|---------------|
| 5 | One table: item, price, confidence, reason | Agree or change the prices |

Skip the checkpoint if the seller already gave the price.

## Audit

| Check | Pass Condition |
|-------|----------------|
| Evidence | Sold and asking prices are kept apart |
| Honesty | Low or missing evidence is stated |
| Agreement | The saved price is the one the seller agreed |

## Outputs

| Artifact | Location | Format |
|----------|----------|--------|
| Price | `output/[slug]-price.md` | Agreed price, confidence, sales used, private lowest if given |
