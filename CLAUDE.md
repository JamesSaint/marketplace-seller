# marketplace-seller (Layer 0)

{{One line: what goes in, what comes out.}}

## Folder map

```
marketplace-seller/
├── CLAUDE.md          Layer 0: you are here
├── CONTEXT.md         Layer 1: task routing
├── inbox/             Layer 4: raw source material, one folder per slug
├── shared/            Layer 3: references used by more than one stage
├── stages/
│   ├── 01-intake/
│   ├── 02-price/
│   ├── 03-listing/
│   ├── 04-publish/
│   ├── 05-manage/
└── setup/questionnaire.md
```

## Naming conventions (ICM)

- Folders and files: `lowercase-with-hyphens`, no spaces.
- Stage folders: zero-padded prefix, `01-name`, `02-name`.
- Output artifacts: `[topic-slug]-[artifact-type].md`, e.g. `governance-is-a-chain-article.md`.
- Dated files: `YYYY-MM-DD-topic.ext`.
- Fixed names keep their case: `CLAUDE.md`, `CONTEXT.md`, `AGENTS.md`, `README.md`, `SKILL.md`, and any name a tool or the existing repo requires.

## Rules

- Read only what the active stage's Inputs table lists. Never read another run's `output/`.
- Stage-only references go in that stage's `references/`; shared ones in `shared/`.

## Triggers

| Say | Do |
|-----|----|
| `setup` | Run `setup/questionnaire.md` |
| `status` | Show saved outputs and approval state; file presence alone is not completion |
