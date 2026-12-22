# marketplace-seller

A skill for selling second-hand items on eBay UK and Facebook Marketplace together. It works with any assistant that can read Markdown: Claude, Codex, a local Qwen model or a person.

- **Use:** send photos and say "sell this". You get one table of prices to approve, then live listings
- **Start:** `SKILL.md`
- **Set up:** copy `shared/seller-example.md` to `shared/seller.local.md` and fill it in
- **Test:** `python3 -m unittest discover -s tests`

## Install

Link this folder into the skill folder your assistant reads:

```sh
ln -s "$PWD" ~/.agents/skills/marketplace-seller   # Codex and other assistants
ln -s "$PWD" ~/.claude/skills/marketplace-seller   # Claude
ln -s "$PWD" ~/.cline/skills/marketplace-seller    # Cline, including local models
```

An assistant without skill folders can be told: "Read SKILL.md in this folder and follow it."

## Local models

Tested on 21 December 2026 with Ollama:

- **Writing listings from a plain message** (`coder30`, a 30B model): right shape and fast, about 10 seconds for three items. It adds unproven phrases such as "signs of wear", asks some needless questions and sets prices with no evidence. `check` and `table` flag what they can. Read its text before saying yes.
- **Reading photos** (`qwen3-vl:4b`): weak. It read a cabin hook's length to within about a centimetre, called a factory slot a crack, got a bracket's size wrong, and gave no answer for a mattock.

So with a local model, give it the facts in words. `scripts/draft-local.py` can suggest a first draft from one photo, but someone must check every line. It sends photos to Ollama on this computer and nowhere else.

Publishing needs a browser the assistant can control. Without one, the skill stops at text ready to paste.

## Private data

Photos, listing files, records and seller details are ignored by git.
