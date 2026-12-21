# 01-intake

Turns photos into a facts file for each item.

## Inputs

| Source | File/Location | Section/Scope | Why |
|--------|---------------|---------------|-----|
| Photos | `../../inbox/[slug]/` | Every image | The evidence |
| Safety | `../../shared/safety-rules.md` | Full file | Limits |
| Listing rules | `../../shared/listing-rules.md` | "Facts", "Several items" | What counts as a fact |

Do not load anything else. Do not read other `output/` folders.

## Process

1. Look at every photo. Group them by item, and copy them to `../../inbox/[slug]/`.
2. For each item write what it is, any readable brand or model, size, what is included, and every flaw, naming the photo.
3. No sight of photos? Ask the seller to describe each item, with size and flaws. `python3 scripts/draft-local.py` can suggest a draft from one photo, but it is often wrong: have the seller confirm every line.
4. List what the photos cannot show: does it work, exact model, anything missing.
5. Run the Audit. Revise until it passes.
6. Save to `output/`, then do the checkpoint.

## Checkpoints

| After Step | Agent Presents | Human Decides |
|------------|----------------|---------------|
| 6 | Item list with the count, all open questions together, and whether to sell singly or bundled | Answers and grouping |

If nothing is open and the grouping is obvious, carry on without stopping.

## Audit

| Check | Pass Condition |
|-------|----------------|
| Source | Each fact names a photo or the seller |
| Count | Every photo belongs to an item |
| Guesses | Uncertain points sit under "Unsure", not in the facts |

## Outputs

| Artifact | Location | Format |
|----------|----------|--------|
| Facts | `output/[slug]-facts.md` | Headings: Item, Condition, Included, Size, Photos, Unsure |
