# eBay UK guide

Observed on a private UK seller account on 21 December 2026. Screens change: trust the page over this file, and update this file when they differ.

## Start a listing

1. Open `https://www.ebay.co.uk/sl/prelist/identify?title=WORDS+JOINED+WITH+PLUS&isUid=false&sr=sug`. The words become the title.
2. If offered product matches, choose "Continue without match" unless one is exactly the item. If asked for a category, choose the one that truly fits.
3. Choose the condition, then "Continue to listing". The form saves itself as a draft.

## Fill in the form

Do it in this order. Earlier changes reset later parts of the page.

1. **Photos.** Upload one at a time and wait for the count to go up.
2. **Item specifics.** eBay ticks guesses taken from the photos. Untick what is wrong or unproven. Real examples: a fibreglass "blade" on a steel tool, a one-year warranty on a used pickaxe, a guessed part number.
3. **Description.** Replace any prefilled text, then read it back.
4. **Delivery.** Choose "Local collection only", or set postage. A real parcel size matters: anything over 61 x 46 x 46 cm is "Oversized".
5. **Price.** Fill in "Buyer will pay", not "Item price". eBay adds a Buyer Protection fee on top of the item price, so this keeps the price equal to Marketplace.
6. **Quantity**, if more than one.
7. **Allow offers.** It starts on. Turn it off unless the seller wants offers.
8. **Promoted listing.** Leave it off. It costs money.

## Check before "List it"

Read these from the page, not from memory: price, quantity, delivery, offers off, promotion off, fee £0.00, description. `scripts/ebay-form-check.js` returns them all if your browser tool can run page scripts.

## After "List it"

Live means the page says "Your listing is now live" and shows an item number. Anything else is not live. Read the red message at the top of the form.

| Message | Meaning and action |
|---------|--------------------|
| "bladed items can be sold and delivered only to customers aged 18 or older" | Collection is not allowed. It needs postage with an age check on delivery. Stop: the seller decides whether to post it or keep it on Marketplace only |
| "Seller is not eligible for managed postage" | Seen on a pickaxe set to collection only. A new form and "Oversized" did not clear it, and the cause is unknown. Stop and report it |

A maul and a cutter mattock were both refused as bladed. Warn the seller before starting on any similar tool.

## Change a price

Open the live listing's revise form, change "Buyer will pay", save, then read the public price back.

"My eBay" shows the seller's share, which is lower than the buyer's price. A £6 item showed as £5.51. That is not a mistake.
