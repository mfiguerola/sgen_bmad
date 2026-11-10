# BMad module `sng` — SNG Project Extensions

Project-owned BMad module. The BMad installer reads it with `--custom-source`, deploys its skills to `.agents/skills/`,
registers them in `_bmad/_config/` and adds their rows to the `bmad-help` catalog. Because the installer reinstalls the
module from this folder on every run, these skills survive BMad upgrades.

| Skill             | Purpose                                                                                                                                                               |
| ----------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `sng-atdd`        | Lean red phase between `bmad-build` / `bmad-build-auto`'s plan step (spec `ready-for-dev`) and its implement step: skipped acceptance tests in code plus a `## ATDD` section in the spec. Replaces the TEA loop. |
| `sng-investigate` | Fork of `bmad-investigate` (BMAD 6.8.0, MIT), which upstream retired in 6.10.0.                                                                                       |

## Editing rules

- Edit skills **here**, never in `.agents/skills/`: the installed copies are overwritten on every install.
- Team-wide tweaks that do not change the skill itself go in `_bmad/custom/<skill>.toml`, like any BMad skill.
- After editing, reinstall (below) and commit both this folder and the regenerated install files.

## Install or update

Run `make bmad-update` at the repo root — it wraps the installer with this folder as `--custom-source`, the pinned
version, and `--no-shims`. Equivalent raw command:

```bash
npx --yes bmad-method@6.12.4 install --action update \
  --modules core,bmm --tools windsurf \
  --custom-source ./tools/bmad-sng --no-shims --yes
```

Always pass this folder as a custom source. The installer records the source as an **absolute path** in
`_bmad/_config/manifest.yaml`, so an update run without `--custom-source` on another machine skips the module — use
the Makefile target, not bare `npx bmad-method install`. Pin the `bmad-method` version to whatever this repo has
installed (check `_bmad/_config/manifest.yaml`).

## Architecture & verification notes

- **Standalone skill vs. `bmad-build` fork:** `sng-atdd` is intentionally kept as an independent skill rather than forking `bmad-build` or `bmad-build-auto`. In BMAD 6.12, `bmad-build` step-02 ends with an explicit **"Approve and stop"** checkpoint (and `bmad-build-auto` supports halting at `status: ready-for-dev` after planning); `sng-atdd` runs at that boundary, writes the `## ATDD` section (including activation instructions for the context-free implementation subagent), and `bmad-build` / `bmad-build-auto` resumes straight into step-03 implementation. Gate enforcement and review auditing live in `_bmad/custom/bmad-build.toml`, `_bmad/custom/bmad-build-auto.toml`, and `_bmad/custom/bmad-code-review.toml`, avoiding fork maintenance and upstream drift ahead of BMAD v7.
- **Verification scope in this repository:** Because `sgen_bmad` is a workflow/template repository without application code or a test runner, verification here is structural (`make bmad-update`, TOML customization merge via `resolve_customization.py`, and snapshot rendering via `render_skill.py`). End-to-end execution of red-phase test scaffolds happens in downstream projects that contain production code and test suites.

