# 02-publish

Turns agreed listings into live ones, seen and recorded.

## Inputs

| Source | File/Location | Section/Scope | Why |
|--------|---------------|---------------|-----|
| Listings | `../01-prepare/output/[slug]-listing.json` | Full file | What to publish |
| Safety | `../../shared/safety-rules.md` | Full file | Limits |
| Accounts | `../../shared/seller.local.md` | "Accounts" | Which account each site should be signed in as |
| eBay | `../../shared/ebay-guide.md` | Full file | Only if publishing there |
| Marketplace | `../../shared/facebook-guide.md` | Full file | Only if publishing there |
| Gumtree | `../../shared/gumtree-guide.md` | Full file | Only if publishing there |
| Vinted | `../../shared/vinted-guide.md` | Full file | Only if publishing there |

Do not load anything else. Do not read other `output/` folders.

## Process

1. No browser you can control? Run `python3 scripts/seller.py pack FILES`, hand over the text, say nothing is live, and stop.
2. **Sign-in check.** Open every site in the files and check you can read the pages. On each, see whether someone is signed in and that the name shown matches "Accounts".
   - Any site not signed in, or with a blank "Accounts" line: send one message covering every such site. Name the site, the account and how it signs in, and ask the seller to sign in in this browser. Tick "keep me signed in" if the site offers it, and have the browser's password manager fill in the password. For a blank line, ask setup question 8 in the same message.
   - Wait for "done", then check again. Write any new account details under "Accounts". Never a password or code.
   - Signed in as a different account: stop that site and ask.
3. Look through the live listings so nothing goes up twice.
4. Work through the items, one form at a time on each site: fill in, read back against the file, publish, see it live.
5. After each one run `python3 scripts/seller.py record FILE --site SITE --id ID`. Give the eBay item number; the ID is optional elsewhere.
6. Refused? Keep the exact message, move to the next item, and put it to the seller at the end.
7. Run the Audit, save the report and give the seller its table.

The Gumtree and Vinted guides have not yet been checked on a real listing. On the first one, follow the page, then update the guide from what you saw.

## Checkpoints

| After Step | Agent Presents | Human Decides |
|------------|----------------|---------------|
| 7 | Refused items only: the reason and one recommendation | What to do with them |

## Audit

| Check | Pass Condition |
|-------|----------------|
| Live | Each "live" was seen on the seller's own listings page |
| Price | The live buyer price matches the file |
| Cost | No fee, promotion or boost was accepted |

## Outputs

| Artifact | Location | Format |
|----------|----------|--------|
| Report | `output/[batch]-published.md` | Table: item, price, then one column per site used: link, "live" or the reason |
