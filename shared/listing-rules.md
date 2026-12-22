# Listing rules

## Facts

- Write only what the photos show or the seller said. Put everything else under `unsure` and ask, or leave it out.
- A tape measure in the photo gives a measurement: write "about 18 cm".
- Before you finish, take each sentence and name the photo or the seller's words behind it. No source: delete it. "Signs of wear" and "light marks" need a source too.
- Unknown is a question, not a flaw. "I don't know if the battery holds charge" becomes "Battery untested" in the text and a question under `unsure`.
- Anything with a plug, battery or motor: say whether it was tested, and ask if you do not know. Ask for the brand and model if they are missing.
- Ask no more than three questions per item. Never ask what the seller already told you, or whether a hook, bracket or hand tool "works".
- State every visible flaw. Buyers forgive flaws they were told about.
- Say what is missing: "Screws not included".
- Do not write "works perfectly", "barely used" or "genuine" unless the seller confirmed it.

## Title

- Use the words a buyer types: brand, model, what it is, size, condition.
- eBay allows 80 characters. Keep Marketplace titles to about 65 so they read on a phone.
- No block capitals, emoji or price.

## Description

Short plain paragraphs, in this order:

1. What it is, with size.
2. Condition and flaws, "as shown".
3. What is and is not included.
4. Collection or postage, and the area.

Payment method goes on Marketplace only. Do not mention cash on eBay.

## Several items

- Different items: one listing each, unless the seller wants a bundle.
- Identical items on eBay: one listing with the quantity set. eBay does not allow duplicate fixed-price listings of the same item from one seller.
- Identical items on Marketplace: separate listings marked "(1 of 2)" and "(2 of 2)", if the seller wants them separate.
- Matching parts sold separately: say so in both listings.

## Listing file

One JSON file per item. `scripts/seller.py check` enforces it.

| Field | Meaning |
|-------|---------|
| `slug` | lowercase-with-hyphens name |
| `sites` | `["ebay", "facebook"]`, or one of them |
| `title` | Title for both sites, or use `ebay_title` and `facebook_title` |
| `price` | What the buyer pays, in pounds, per item |
| `lowest_private` | Optional. Never shown in a pack |
| `condition` | `New`, `Used - Like New`, `Used - Good`, `Used - Fair` or `For parts` |
| `description` | Text without payment details |
| `payment` | Marketplace line, such as "Cash on collection." |
| `quantity` | Number of identical items |
| `ebay_delivery` | `collection`, `post` or `both` |
| `photos` | Paths, best photo first, relative to the project root |
| `bladed` | `true` for axes, mauls, mattocks, knives and similar |
| `sold_prices` | Real sold prices you found, as numbers. Leave it `[]` if you found none or did not look. Never estimate them |
| `agreed` | `true` once the seller has said yes to the price and sites |
| `unsure` | Open questions. Must be empty before publishing |

`stages/01-prepare/references/example-listing.json` is a worked example. Copy its fields, never its wording or price.
