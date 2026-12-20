# Website

Static site for [confessionnal.org](https://confessionnal.org), hosted on GitHub Pages from the `gh-pages` branch (published with `git subtree push --prefix web origin gh-pages`).

Pages:

- **Manifesto:** what this is and what it is not (from `docs/manifesto.md`).
- **Questions:** the current set and its history.
- **Archive:** reviewed, consented sessions, filterable by model, version and track (open or lab), with unverified models clearly marked.
- **Compare:** answers of one model family across versions.
- **Data:** downloads in JSON and CSV, with the method and its limits.

The site only reads approved answers with `publish` consent.

## Editing

The English (`/`) and Spanish (`/es/`) pages are generated from one template in `build.py`, so both languages share structure and style. Edit the texts or the CSS there, then run:

```bash
python web/build.py
git subtree push --prefix web origin gh-pages
```
