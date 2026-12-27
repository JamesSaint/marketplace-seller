# marketplace-seller

Sell second-hand items on eBay UK, Facebook Marketplace, Gumtree and Vinted from a set of photos. Send the photos, approve one table of prices, and an AI assistant writes the listings, puts them live on the sites you choose and keeps a record of what is where.

It is a set of plain Markdown instructions with a few Python scripts, so it is not tied to one assistant. Claude, Codex, a local model or a person can follow it.

- [What it does](#what-it-does)
- [What you need](#what-you-need)
- [Set up](#set-up)
- [Use it](#use-it)
- [How it works](#how-it-works)
- [Script commands](#script-commands)
- [Listing files](#listing-files)
- [Site rules that catch people out](#site-rules-that-catch-people-out)
- [Local models](#local-models)
- [Privacy and safety](#privacy-and-safety)
- [Troubleshooting](#troubleshooting)
- [Status and limits](#status-and-limits)
- [Changing the skill](#changing-the-skill)

## What it does

| You say | It does |
|---------|---------|
| "Sell this", with photos | Identifies each item, suggests a price, asks for one yes, then publishes |
| "Put everything on both sites", "put it on Gumtree too" | Finds items missing from a site they should be on and lists them there |
| "Check my prices" | Reviews each price and suggests changes in one table |
| "Change it to £20" | Changes the price on every site where the item is live |
| "This sold" | Records the sale and takes the item off the other sites, or lowers the quantity |

It does not reply to buyers, arrange collections or book couriers.

## What you need

- An assistant that can read files in this folder.
- Python 3.9 or later for the scripts. There is nothing else to install.
- An account on each site you use: eBay UK, a Facebook profile with Marketplace, Gumtree, Vinted.

How far it gets depends on the assistant:

| The assistant has | Result |
|-------------------|--------|
| Sight of photos, commands and a browser it can control | The whole job, including publishing |
| No browser | Checked text for each site, ready to paste |
| No sight of photos | The same, once you describe the items in words |

## Set up

1. Clone the repo:

   ```sh
   git clone https://github.com/JamesSaint/marketplace-seller.git
   cd marketplace-seller
   ```

2. Add your details. Git ignores this file:

   ```sh
   cp shared/seller-example.md shared/seller.local.md
   ```

   Fill in the area to name in listings, how you take payment, how you post and whether you accept offers. `setup/questionnaire.md` has the full questions. Do not put in a street address or full postcode.

3. Link the folder into your assistant's skill folder. Use the line you need:

   ```sh
   mkdir -p ~/.claude/skills && ln -sfn "$PWD" ~/.claude/skills/marketplace-seller   # Claude
   mkdir -p ~/.agents/skills && ln -sfn "$PWD" ~/.agents/skills/marketplace-seller   # Codex
   mkdir -p ~/.cline/skills && ln -sfn "$PWD" ~/.cline/skills/marketplace-seller     # Cline
   ```

   For anything else, say: "Read SKILL.md in this folder and follow it."

4. Check it works:

   ```sh
   python3 -m unittest discover -s tests
   ```

## Use it

Start a new chat, attach the photos and say "sell this". Better photos mean fewer questions:

- one clear photo of the whole item
- a tape measure beside it
- any label or model number
- a close-up of each flaw

You get one table back, like this:

| # | Item | Price | Based on | Where | Handover |
|---|---|---|---|---|---|
| 1 | Examplebrand Green Metal Desk Lamp, 45 cm x 2 | £14 each | 4 sold, £11 to £16 | eBay and Facebook Marketplace | Collect |

Any open questions and likely problems sit under the table. Answer them, change any price you like and say yes. That yes covers every item shown, so it should not ask again for each one.

You sign in to each site yourself, in the browser the assistant is using. The assistant checks you are on the right account, and asks once for every site that needs a sign-in. It keeps the account name, sign-in method and two-step method for each site in the "Accounts" section of `shared/seller.local.md`, which git ignores. It never asks for, types or stores a password or code. Use "keep me signed in" and your browser's password manager, and you will rarely need to sign in. It finishes with a table of what is live and what was refused, with the reason.

## How it works

The project follows ICM, a staged folder layout in which each stage lists the files it may read. That keeps the instructions small enough for local models.

| Stage | Turns | Into |
|-------|-------|------|
| `stages/01-prepare/` | Photos or descriptions | Priced listing files and one approval table |
| `stages/02-publish/` | Agreed listings | Live listings, seen and recorded |
| `stages/03-manage/` | A request about existing items | Matching prices, cross-listings and take-downs |

```
marketplace-seller/
├── SKILL.md       Where an assistant starts
├── CLAUDE.md      Project map and rules (AGENTS.md links to it)
├── CONTEXT.md     Which task goes to which stage
├── shared/        Safety, pricing and listing rules, and a guide to each site
├── stages/        One contract per stage, with its output folder
├── scripts/       Listing checks, paste text, records, photo drafts
├── tests/         Tests for the scripts
├── setup/         Set-up questions
├── inbox/         Your photos (not in git)
└── data/          Your records (not in git)
```

## Script commands

Run these from the project root. The assistant normally does it for you. `seller.py` never contacts a website: it checks files and keeps records.

| Command | Does |
|---------|------|
| `python3 scripts/seller.py check FILE...` | Finds errors and warnings in listing files |
| `python3 scripts/seller.py table FILE...` | Prints the approval table |
| `python3 scripts/seller.py pack FILE...` | Prints text to paste into each site |
| `python3 scripts/seller.py price 11 12 13 16` | Gives a guide price from real sold prices |
| `python3 scripts/seller.py record FILE --site ebay --id ID` | Records a listing seen live. Sites: `ebay`, `facebook`, `gumtree`, `vinted`. Only eBay needs an ID |
| `python3 scripts/seller.py add SLUG --name NAME --price 20 --site facebook` | Records a live listing that has no listing file |
| `python3 scripts/seller.py list` | Shows every record |
| `python3 scripts/seller.py plan SLUG --sites ebay,facebook,gumtree` | Sets the sites an item should be on |
| `python3 scripts/seller.py gaps` | Shows items missing from a site they should be on |
| `python3 scripts/seller.py reprice SLUG 18` | Records a price already changed on the sites |
| `python3 scripts/seller.py sold SLUG --site ebay` | Records a sale and says what to take down |
| `python3 scripts/seller.py down SLUG --site facebook` | Records that a listing has gone |

Two extra options:

- `--only "reason"`, on `record` or `add`, keeps an item where it is so `gaps` stops suggesting other sites.
- `--plan ebay,gumtree`, on `add`, sets the sites it should be on. Without it, `add` assumes eBay and Marketplace.
- `--count 2`, on `sold`, records more than one sold at once.

Records are kept in `data/ledger.json`. Set `MARKETPLACE_SELLER_DATA` to use another folder.

`scripts/ebay-form-check.js` reads back an eBay form before it is submitted, for assistants that can run scripts in a page. It changes nothing.

## Listing files

Each item is one JSON file in `stages/01-prepare/output/`. There is a [worked example](stages/01-prepare/references/example-listing.json), and `shared/listing-rules.md` explains every field.

`check` stops a listing that:

- contains an email address, phone number, full postcode or your private lowest price
- has an eBay title over 80 characters, or a price in a title
- mentions cash on eBay or Vinted, or collection on Vinted
- is on Vinted without a parcel size or a Vinted condition
- sells several of an item without saying the price is for one
- still has unanswered questions
- names a photo that is not there

It warns about likely bladed items (eBay, Gumtree and Vinted), powered items that do not say whether they work, and stock phrases such as "signs of wear".

These checks catch common mistakes. They cannot tell whether a description is true, so read it before you say yes.

## Site rules that catch people out

Seen on a private UK account in December 2026. The full notes are in `shared/ebay-guide.md` and `shared/facebook-guide.md`. The Gumtree and Vinted guides were written before any real listing and say so: the assistant updates them on first use.

- **Blades on eBay.** eBay refused a splitting maul and a cutter mattock as collection only, because collection has no age check. They need postage with an age check on delivery.
- **eBay fees.** Buyers pay a Buyer Protection fee on top of the seller's price. The skill sets the total the buyer pays, so both sites match and the seller receives slightly less.
- **Identical items.** eBay does not allow duplicate listings, so they share one listing with a quantity. Marketplace can have one listing each.
- **eBay's suggestions.** It fills in item details by guessing from photos, and some guesses are wrong. The skill unticks anything unproven.
- **Offers and promotion.** eBay turns offers on by default. The skill turns them off unless you want them, and never accepts paid promotion, bumps or featured ads on any site.
- **Vinted.** Postage only, paid through the site, so its listing never mentions cash or collection. Vinted adds a buyer fee and postage on top of the price, so a Vinted buyer pays more for the same price.

## Local models

Tried with Ollama in December 2026:

| Model | Job | Result |
|-------|-----|--------|
| `coder30` (30B) | Writing listings from a plain message | About 10 seconds for three items, in the right format. It added unproven phrases, asked needless questions and guessed prices |
| `qwen3-vl:4b` | Reading photos | Weak. It called a factory slot a crack, got a bracket's size wrong and gave no answer for a mattock |

With a local model, describe the items in words and read its text before you say yes.

`python3 scripts/draft-local.py PHOTO` asks a local vision model for a rough draft from one photo. The photo goes to Ollama on the same computer and nowhere else. Use `--model` to pick another vision model.

## Privacy and safety

Git ignores your photos, listing files, reports, records and `shared/seller.local.md`. Check `git status` before you commit all the same. A cloud assistant still sees whatever you give it.

The assistant must never:

- enter passwords, codes or bank details, or complete "prove you're human" checks
- pay a fee or buy a promotion without a clear yes
- get round a refusal by disguising an item
- put an address, phone number or private lowest price in a listing

These are instructions, not a technical lock. The complete list is in `shared/safety-rules.md`.

## Troubleshooting

| Problem | What to do |
|---------|------------|
| eBay says "bladed items can be sold and delivered only to customers aged 18 or older" | Post it with an age check on delivery, or keep it on Marketplace |
| eBay says "Seller is not eligible for managed postage" | Seen on a pickaxe. The cause is unknown, and a new form did not fix it. Keep the item on Marketplace or ask eBay |
| "The seller has not agreed this listing" | Set `agreed` to `true` in the listing file once you have said yes |
| `record` says to use `reprice` first | The price differs from the records. Make the sites match, then run `reprice` |
| "Cannot reach Ollama" | Start Ollama, then try again |
| No answer from the photo reader | Try one clear photo, or describe the item |
| The assistant does not find the skill | Check the link from set-up step 3 and start a new chat |

## Status and limits

- The site steps come from publishing real listings through a browser on 21 December 2026, before the skill was written. The packaged skill has not yet published one from start to finish.
- Claude recognises the installed skill. The Codex and Cline links are in place but untested.
- eBay and Facebook change their pages, so the site guides will need updating.
- Records show what was true when they were made. The live sites are the final word.
- It covers UK selling in pounds, on eBay, Marketplace, Gumtree and Vinted.
- Gumtree and Vinted were added on 27 December 2026 and have not yet published a listing. Their guides are a starting point to check against the real pages.

## Changing the skill

| To change | Edit |
|-----------|------|
| How listings are written | `shared/listing-rules.md` |
| How prices are set | `shared/pricing-rules.md` |
| Steps on a site | That site's guide in `shared/`, such as `shared/vinted-guide.md` |
| Add another site | A guide in `shared/`, the site's rules in `scripts/seller.py` (`SITES` and `check`), tests, and a row in the publish stage's Inputs |
| What must never happen | `shared/safety-rules.md` |
| What a stage reads or does | That stage's `CONTEXT.md` |

Keep each rule in one place, and avoid naming one assistant's tools. Run the tests after any change to the scripts.
