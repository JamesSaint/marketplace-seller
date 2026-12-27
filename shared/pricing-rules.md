# Pricing rules

## Evidence

- Sold prices show what buyers paid. Asking prices show only what sellers hope for. Keep them apart.
- eBay sold search: `https://www.ebay.co.uk/sch/i.html?_nkw=WORDS&LH_Sold=1&LH_Complete=1&LH_PrefLoc=1`.
- Look in the records first: `python3 scripts/seller.py list`. Price a similar item in line with what the seller already agreed.
- Match brand, model, size and condition. Count one item, not a job lot. UK sales in pounds only.
- A crossed-out price means an offer was accepted and the real price is hidden. Do not count it.
- New shop prices are a ceiling for used items, not evidence of a sale.

## From evidence to price

| Matching sales | Confidence |
|----------------|------------|
| 8 or more | High |
| 4 to 7 | Medium |
| 1 to 3 | Low: say so |
| None, or could not search | It is a judgement. The approval table says so |

`python3 scripts/seller.py price` gives the middle sale, the range and a guide price 10% above the middle for haggling room.

- Heavy or collection-only items reach fewer buyers. Price near the middle sale.
- Under about £10, a quick sale is worth more than an extra pound.
- Use the same buyer price on every site. On eBay that is "Buyer will pay". On Vinted it is the item price: Vinted adds its buyer fee and postage on top, so say so rather than cutting the price.

The seller decides. Give one recommended price per item, not a menu. Spend effort in proportion: a £3 hook needs a quick look, a £300 bike needs real comparisons.
