# Tasks

- [x] Check that neither anthill/ nor any installed dependency calls `PIL.ImageMath`.
- [x] Add `--ignore-vuln CVE-2026-137940` with its reason to both audit workflows.
- [x] Test that both ignore lists are identical and each id has a written reason.
- [ ] Acceptance: the dependency audit passes on the next PR and on the next scheduled run of main.
- [ ] Remove the ignore when a fixed Pillow is released.
