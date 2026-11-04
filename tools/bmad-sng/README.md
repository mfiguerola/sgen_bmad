# BMad module `sng` — SNG Project Extensions

Project-owned BMad module. The BMad installer reads it with `--custom-source`, deploys its skills to `.agents/skills/`,
registers them in `_bmad/_config/` and adds their rows to the `bmad-help` catalog. Because the installer reinstalls the
module from this folder on every run, these skills survive BMad upgrades.

| Skill             | Purpose                                                                                                                                                               |
| ----------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `sng-atdd`        | Lean red phase between story creation and `bmad-build`: skipped acceptance tests in code plus a `## ATDD` section in the story. Replaces the TEA story loop. |
| `sng-investigate` | Fork of `bmad-investigate` (BMAD 6.8.0, MIT), which upstream retired in 6.10.0.                                                                                       |

## Editing rules

- Edit skills **here**, never in `.agents/skills/`: the installed copies are overwritten on every install.
- Team-wide tweaks that do not change the skill itself go in `_bmad/custom/<skill>.toml`, like any BMad skill.
- After editing, reinstall (below) and commit both this folder and the regenerated install files.

## Install or update

Always pass this folder as a custom source. The installer records the source as an **absolute path** in
`_bmad/_config/manifest.yaml`, so an update run without `--custom-source` on another machine skips the module.

```bash
npx --yes bmad-method@6.12.4 install --action update \
  --modules core,bmm --tools windsurf \
  --custom-source ./tools/bmad-sng --no-shims --yes
```

Pin the `bmad-method` version to whatever this repo has installed (check `_bmad/_config/manifest.yaml`).
