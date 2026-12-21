---
name: marketplace-seller
description: Sells second-hand items on eBay and Facebook Marketplace together. Turns photos into priced, checked listings, publishes them on both sites, changes prices, cross-lists what is only on one site, and tracks what must come down when something sells. Use for "sell this", "list these on eBay and Marketplace", "put everything on both", "check my prices", "change the price" or "this sold".
---

# Marketplace seller

Photos in, live listings on eBay and Facebook Marketplace out. UK selling, prices in pounds, British English.

It is written for any assistant: Claude, Codex, a local Qwen model, or a person with a keyboard. Nothing here depends on one of them. "You" means whoever is doing the work.

This file sits in the project root. Paths below are relative to it. If the skill was opened through a link, work from the real folder.

## Start here

1. Read `shared/safety-rules.md`. It applies to every stage.
2. Work out what you can do, using the table below. Say so if it limits the job.
3. Open `CONTEXT.md`, pick the stage, then read that stage's `CONTEXT.md` and only the files its Inputs table lists.

| You have | You can do |
|----------|------------|
| Text only | Write, price from figures supplied, check and pack listings. The seller supplies the facts and pastes the result |
| Text and sight of photos | The above, plus read the facts from photos |
| File and command access | The above, plus run `scripts/` and keep the records |
| A browser you can control, signed in by the seller | Everything, including publishing |

Never claim a step your tools cannot do. Without a browser, finish at the paste-ready pack and say the listings are not live.

## The short version

| Seller says | Stages |
|-------------|--------|
| "Sell this", with photos | 01 to 04 |
| "What's it worth?" | 02 |
| "Put everything on both sites" | 05, then 03 and 04 for each gap |
| "Change the price", "this sold" | 05 |

## How to work with the seller

- Ask every open question at once, then get on with it. Do not drip-feed questions.
- Test your browser before asking anyone to sign in. Ask for a sign-in once, in the browser you will actually use.
- The seller's clear instruction to list, with agreed prices, is the go-ahead for those items on those sites. Do not ask again for each one.
- Give one short line of progress per item. Say what is live, what is not, and why.
- A listing is live only when you have seen it live. A pressed button is not proof.

## Scripts

Plain Python 3.9 or later, nothing to install. Run from the project root.

| Command | Does |
|---------|------|
| `python3 scripts/seller.py check FILE.json` | Checks a listing before it is used |
| `python3 scripts/seller.py pack FILE.json` | Prints paste-ready text for each site |
| `python3 scripts/seller.py price 20 25 30` | Works out a guide price from real sold prices |
| `python3 scripts/seller.py gaps` | Lists items missing from one site |
| `python3 scripts/seller.py sold SLUG --site ebay` | Records a sale and says what to take down |
| `python3 scripts/draft-local.py PHOTO` | Rough first draft from one photo, using a vision model in Ollama on this computer. Often wrong |

`python3 scripts/seller.py --help` shows the rest.
