# Profile refresh

`python3 scripts/update_profile.py` refreshes the README's generated sections and the SVG files in `assets/generated/`. Python 3.12+ and the GitHub CLI are available in the workflow. The script has no third-party Python dependencies.

The daily workflow also supports **Actions → Refresh public profile → Run workflow**. It runs when the generator or workflow changes on `main`. Generated commits do not trigger another refresh. Assets are checked in, so the README keeps displaying the last successful result if GitHub is temporarily unavailable.

## Data sources and privacy

- Public owned repositories: GitHub's unauthenticated REST endpoint. No private-repository API is queried.
- Pinned repository names: GraphQL using the workflow token, intersected with the public repository list. With no usable pins, the six most recently pushed public, non-fork, non-archived repositories are selected.
- Contribution levels: the publicly visible GitHub contribution calendar. This may include anonymized private contribution totals if the account already exposes them publicly; no private repository names or activity details are fetched.
- Project descriptions come from repository metadata. Contact-like email addresses and long phone-like numbers are redacted in generated SVG text. Keep public repository descriptions suitable for publication; the generator cannot identify every kind of sensitive identifier.
- No profile biography, university identifiers, contact details, commit messages, or event payloads are requested. Education and city appear only in manually maintained profile content.

Gitropolis is a decorative metropolitan SVG generated from the public contribution calendar. Dates are remapped into a wide 42 × 9 city, with activity driving building tiers and the busiest dates placed downtown. City structures and districts are marked as simulated metrics. Reduced-motion preferences hide moving vehicles and preserve the static city.

## Validation

```sh
python3 -m unittest discover -s scripts -p 'test_*.py' -v
```

For an offline refresh, pass `--fixtures /path/to/directory` containing `repos.json` (a REST repository array or paginated array), `pins.json` (the pinnedItems GraphQL response), and `calendar.html` (GitHub's public contribution calendar HTML). Fixtures are not committed.
