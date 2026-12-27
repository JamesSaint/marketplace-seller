---
name: marketplace-seller
description: Sells second-hand items on eBay, Facebook Marketplace, Gumtree and Vinted together, from photos to live listings. Also cross-lists items to the other sites, checks and changes prices, and says what to take down when something sells. Use for "sell this", "list these", "put everything on both", "put it on Gumtree too", "list it on Vinted", "check my prices", "change it to £20" or "this sold". Use it instead of mp-list, mp-price and mp-crosspost when eBay, Gumtree, Vinted or more than one site is involved.
---

# Marketplace seller

The seller sends photos and says yes once. You do the rest, and finish with listings live on every site agreed.

Sites: eBay, Facebook Marketplace, Gumtree and Vinted. Suggest the seller's usual sites from `shared/seller.local.md` unless they name others, and ask which to use if their details say so. Vinted is postage only, so leave it off anything that will not be posted.

Written for any assistant: Claude, Codex, a local Qwen model or a person. "You" means whoever is doing the work. UK selling, pounds, British English. Paths are relative to this file's real folder.

## "Sell this"

1. **Look.** Read `shared/seller.local.md` and `shared/listing-rules.md`. Work out from the photos what each item is, its size, its flaws and what is missing.
2. **Price.** Follow `shared/pricing-rules.md`.
3. **Write** one file per item: `stages/01-prepare/output/[slug]-listing.json`. Copy the shape of `stages/01-prepare/references/example-listing.json`.
4. **Ask once.** Run `python3 scripts/seller.py table FILES`. Send that table with your open questions, all in one message. It asks which sites as well as prices. This is the only planned stop. Skip it if the seller already gave prices and sites and nothing is unclear.
5. **Publish** as `stages/02-publish/CONTEXT.md` says. The yes covers every item in the table, on the sites shown. Do not ask again per item.
6. **Report** one table: item, price, then one column per site. Put anything refused at the top, with the reason.

## Other requests

| Seller says | Do |
|-------------|----|
| "Put everything on both", "put it on Gumtree too", "list it on Vinted" | `stages/03-manage/CONTEXT.md`, "Cross-list" |
| "Check my prices" | `stages/03-manage/CONTEXT.md`, "Price check" |
| "Change it to £20" | `stages/03-manage/CONTEXT.md`, "Price change". That is the yes: change it on every site it is live on |
| "This sold" | `stages/03-manage/CONTEXT.md`, "Sold" |

## Do not waste the seller's time

- Decide what you can. Ask only what changes the listing and cannot be seen: does it work, exact model, one lot or separate.
- Test that you can control the browser before asking for a sign-in. Check who is signed in against "Accounts" in `shared/seller.local.md`, then ask once, for every site needed, in the browser you will use. Store new account details there; never a password or code.
- If one route fails twice, switch route or say so. Do not keep trying in silence.
- While working, give one short line per item: "Mattock is on Marketplace. eBay next."
- One refused item does not hold up the others.
- Say "live" only when you have seen it live.

## What you need

| You have | You can do |
|----------|------------|
| Sight of photos, commands and a browser you control | Everything |
| No browser | Up to `python3 scripts/seller.py pack FILES`, which gives text to paste. Say nothing is live |
| No sight of photos | Ask the seller to describe the items in words, then carry on |
| Text only | Write the title, price and description from what you are told |

Never claim a step your tools cannot do. `shared/safety-rules.md` always applies: read it before touching any site.
