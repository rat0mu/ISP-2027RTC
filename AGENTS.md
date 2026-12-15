# Repository instructions

Scope: this entire 2027RTC repository.

- Read README.md, CONTRIBUTING.md and the relevant directory README before edits.
- Treat docs/architecture.md and docs/interfaces.md as drafts until their status changes.
- Do not assume a specific MCU, sensor, pinout or flight configuration from examples.
- Keep the root README brief; put detailed procedures in docs/ and link through docs/README.md.
- Make focused changes. Update affected documentation and interfaces together.
- Before editing any document, read docs/README.md: each topic has one source document ("唯一來源"); other documents only link to it. Follow the "連動修改規則" table there and update the related files in the same change, or state in the PR description why a listed file needs no change.
- Design decisions marked 待決 are for the team to make; do not resolve them while editing documents.
- There is no separate decision log (docs/decisions.md was removed on 2026-12-15). Design choices and their short rationale live in docs/architecture.md; change them there directly.
- Preserve existing user work and necessary third-party source and license information.
- Use relative paths for shared assets. Keep personal configuration and credentials out of commits.
- For hardware or CAD changes, describe affected files and required visual/electrical checks.
- Report only checks performed; distinguish docs, builds, host tests, board tests and system tests.
- For documentation changes, run python3 tools/check_docs.py and python3 tools/check_sync.py.
- A passing documentation check does not validate hardware, firmware or flight readiness.
- GitHub permissions, branch protection, code owners and labels require actual repository configuration.
