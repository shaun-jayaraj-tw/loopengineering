# Gilded Rose kata — working agreement

## Commands
- Run all tests: `python -m pytest -q`
- Run only the readable net: `python -m pytest -q tests/test_characterization.py`
- Regenerate approval baseline: run the approval test, inspect the generated
  `.received.txt`, then copy it over the matching `.approved.txt`.

## Hard rules
- Never edit the `Item` class or its constructor — the kata forbids it.
- Never change behavior in the same commit that changes structure.
- After every edit to `gilded_rose.py`, run the full test suite. Only proceed
  while it is green. If it goes red, stop and show the diff.
- Quality is always clamped to 0..50, except Sulfuras which is fixed at 80.

## Conventions
- One small updater function per item category, dispatched by name.
- Small commits: one logical change each, with a conventional-commit message.