## What changed

## Checks

Run from each folder you changed (`gtm`, `decisions`, `tech-intelligence` or `ai-adoption`).

- [ ] Python tests pass: `pytest -q shared/python/tests recipes/*/python/tests`
- [ ] TypeScript builds and tests pass: `npm run build && npm test`
- [ ] Parity passes: `python tests/parity/run_parity.py`
- [ ] Plan mode runs: `python tests/smoke/plan_all.py`
- [ ] Python and TypeScript changes match each other
- [ ] No API key, personal data or private customer data in code, fixtures or docs
- [ ] Fixtures are synthetic (`.example` domains, fictional names)
- [ ] Docs updated where behaviour, inputs or costs changed

## Maintainer review (Firmable only)

- [ ] No new URL, host or network call. Base URL is still `https://api.firmable.com`
- [ ] No new dependency, or it is justified and passes dependency review
- [ ] No change to `.github/`, lockfiles or how the API key is read, or a second maintainer has reviewed it
- [ ] All checks pass on the latest commit
