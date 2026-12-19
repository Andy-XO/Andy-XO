# Profile README · Maintenance Guide

The profile uses the **Amber Blueprint** theme: an engineering-drawing look with amber on graphite.

## Folder structure

```
Andy-XO/  (special profile repo, must stay Public)
├── README.md               The profile shown on github.com/Andy-XO
├── SETUP.md                This guide
├── assets/
│   ├── hero-banner.svg     Animated hero: title block + quadcopter drawing
│   ├── divider.svg         Dimension-line divider used between sections
│   ├── footer-wave.svg     Title-block footer (name kept so old links still work)
│   ├── badges/             Nine badges whose icons shields.io no longer carries
│   ├── activity.svg        Weekly contribution graph (auto-generated)
│   └── stats.svg           Stats card (auto-generated, do not edit by hand)
├── scripts/
│   ├── gen_activity.py     Builds activity.svg from the contribution calendar
│   └── gen_stats.py        Builds stats.svg from live GitHub data
└── .github/workflows/
    └── stats.yml           Refreshes both cards twice a day (no token needed)
```

## Palette

| Role | Hex |
|------|-----|
| Background (graphite) | `0E0D0B` |
| Panel / badge body | `1C1915` |
| Rule lines | `3A3227` |
| Primary accent (amber) | `FF8A1F` |
| Soft amber | `FFB561` |
| Sand | `E0C9A6` |
| Learning badge body | `3A2410` |
| Text | `F2EDE4` |
| Muted text | `B8AE9C` |
| Dim text | `7A7060` |

To re-skin, find and replace these hex codes across `README.md`, `assets/*.svg` and `scripts/gen_stats.py`.

## Badge conventions

| Tier | Pattern |
|------|---------|
| Core | `badge/<Name>-1C1915?style=for-the-badge&logo=<logo>&logoColor=FF8A1F` |
| Working knowledge | `badge/<Name>-1C1915?style=flat-square&logo=<logo>&logoColor=E0C9A6` |
| Currently learning | `badge/<Name>-3A2410?style=flat-square&logo=<logo>&logoColor=FFB561` |

Logo slugs come from [simple-icons](https://simpleicons.org/). Some brands (LinkedIn, AWS, OpenAI, VS Code and others) are not available there, so those badges are stored as finished SVGs in `assets/badges/`.

## Adding a project

Projects live in section `06 / Featured Projects`.

- **A · Public repositories**: projects with a public repo. Link the `###` title to the repo.
- **B · Ventures and builds**: projects without a public repo.

Each card follows this shape:

```markdown
<sub><code>PRJ-15</code> &nbsp;DOMAIN · SUBDOMAIN</sub>
### [Project Name](https://github.com/Andy-XO/repo)
**One-line pitch**

Two or three sentences on what it does and why it matters.

`Tech` `Tech` `Tech`

<sub>**Architecture:** piece · piece · piece</sub>
```

Upcoming work goes in `07 / Upcoming`; replace a `Coming soon` placeholder card, and move it into section 06 once it ships.

## Stats and activity cards

`scripts/gen_stats.py` pulls public stats (followers, repos, stars, forks, top languages) and writes `assets/stats.svg`. `scripts/gen_activity.py` does the same for the weekly contribution graph, `assets/activity.svg`. The `Refresh Stats Card` workflow runs both twice a day, and whenever the scripts change, with the built-in `GITHUB_TOKEN`. Run them by hand from the Actions tab, or locally:

```bash
python scripts/gen_stats.py Andy-XO assets/stats.svg
python scripts/gen_activity.py Andy-XO assets/activity.svg
```

## Cache busting

GitHub caches README images. After editing `hero-banner.svg`, `divider.svg` or `footer-wave.svg`, bump the `?v=` number on their URLs in `README.md` so the new version shows up.

## Third-party images

| Feature | Service |
|---------|---------|
| Typing line | `readme-typing-svg.demolab.com` |
| Badges | `img.shields.io` |
| Streak | `github-readme-streak-stats.herokuapp.com` |
| View counter | `komarev.com/ghpvc` |

These are public services and can occasionally be slow or rate-limited; everything else is served from this repo.

## Style rules

- No em dashes anywhere (use a colon, comma or `·`).
- Emojis are kept out of headings and cards; section labels use codes like `PRJ-01`, `FOCUS.A`.
