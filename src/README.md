# AyuBase6 web source

`index.html` is generated. Edit the pieces in `src/`, then run `python3 tools/build.py`.

- `src/<area>/NNNN-<id>.html`: one piece = one style or script block (or the page markup), in the folder of the tab it belongs to:
  body, food, mind, health (BMI, Lab Insights, Tracker, Treatment), care (My Day Plan, Health Breaks), clock, footer, shared.
- `src/manifest.txt`: the order the pieces are joined in. The order matters (later styles win), so keep it when moving a piece.
- Change one tab: edit or add a piece in that tab's folder, add it to the manifest right after the last piece of that tab, build.
- `python3 tools/build.py --check`: fails if `index.html` is not what `src/` builds (someone edited `index.html` directly).
- `tools/shots.py save|check tests/baseline`: pictures of every tab and section (phone and desktop). `check` fails on any visual difference.
  After a deliberate design change run `save` again so the new look becomes the reference.
- `tools/check.sh`: runs both checks. Run it before every commit.
- `tools/prune.js`, `tools/deadsel.js`, `tools/rmsel.js`: remove style rules that can never apply (overridden, or needing a class/id that does not exist, or a retired look). Dry run first; run the screenshot check after.

Rules for new code: styles go in the piece of the tab they affect; no `!important` and no `:not(#x1)` id stacking in new styles.
Restore points: branches `stable-v321` (last version before this structure) and `stable-2026-11-29`.

Build: `python3 tools/build.py` writes the minified `index.html` (comments and whitespace out of styles and scripts; no renaming, rules keep their order). `--dev` writes it readable. Needs `cd tools && npm install` once.
Performance: `python3 tools/perf.py <label>` (start-up on a slowed-down phone) and `python3 tools/perf.py compare <a> <b>`; results are kept in `tests/perf/`.
