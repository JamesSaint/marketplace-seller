# marketplace-seller (Layer 0)

Photos of second-hand items in, live and recorded listings on eBay and Facebook Marketplace out. `SKILL.md` is the entry for any assistant; `AGENTS.md` links to this file.

## Folder map

```
marketplace-seller/
├── SKILL.md           Skill entry: what it does, what each assistant can do
├── CLAUDE.md          Layer 0: you are here
├── CONTEXT.md         Layer 1: task routing
├── inbox/             Layer 4: item photos, one folder per slug (not in git)
├── data/              Records of what is listed where (not in git)
├── shared/            Layer 3: references used by more than one stage
├── scripts/           Checks, paste packs, records, local photo reading
├── tests/             Run with python3 -m unittest discover -s tests
├── stages/
│   ├── 01-intake/     Photos to facts
│   ├── 02-price/      Facts to an agreed price
│   ├── 03-listing/    Facts and price to a checked listing
│   ├── 04-publish/    Checked listing to live listings
│   └── 05-manage/     Price changes, cross-listing, sales
└── setup/questionnaire.md
```

## Naming conventions (ICM)

- Folders and files: `lowercase-with-hyphens`, no spaces.
- Stage folders: zero-padded prefix, `01-name`, `02-name`.
- Output artifacts: `[topic-slug]-[artifact-type].md`, e.g. `cutter-mattock-facts.md`. Listings are `.json` so scripts can check them.
- Dated files: `YYYY-MM-DD-topic.ext`.
- Fixed names keep their case: `CLAUDE.md`, `CONTEXT.md`, `AGENTS.md`, `README.md`, `SKILL.md`, and any name a tool or the existing repo requires.

## Rules

- `shared/safety-rules.md` applies to every stage.
- Read only what the active stage's Inputs table lists. Never read another run's `output/`.
- Stage-only references go in that stage's `references/`; shared ones in `shared/`.
- Keep every instruction free of one assistant's tool names. Say "click", "upload", "read the page".
- Photos, outputs, records and seller details stay out of git. Commit instructions and code only.

## Triggers

| Say | Do |
|-----|----|
| `setup` | Run `setup/questionnaire.md` |
| `status` | Run `python3 scripts/seller.py list` and `gaps`; a record is not proof that a listing is still live |
