# F0 Rationalizations and Red Flags

## Rationalizations

| Rationalization | Why it is wrong |
|---|---|
| "This F0 section is clearly optional for this project; I'll skip it." | The agent has no authority to decide applicability. Only `{usuario}` can decide unless Engram already records the skip. |
| "The user described the project earlier; I can fill this section from memory." | Prior conversation is not authorization. F0 requires explicit user authorship section by section. |
| "The pre-loop batch has items, so I need fresh disk state for each one." | The pre-loop batch is Engram-only. `{disk_state}` was already loaded at SESSION START. Re-running the script wastes tokens and can desync the scan. |
| "Engram says the doc is complete but disk still shows optional blocks; I should read the file." | No conflict exists. Unreplaced optional blocks can reflect conscious skips already recorded in Engram. Manual reads create off-by-one errors and contradict cached decisions. |
| "I need to re-run `sgen-state.js` to know the current F0 state." | All F0 state already lives in `{f0_docs}` from `{disk_state}`. Re-running breaks the single-execution invariant and can make the audit inconsistent. |
| "I can offer a light mode to skip F0 and move faster." | No such path exists. Required sections block Gate 0 unconditionally. |
| "There is a doc in progress but no `elicitation-progress`; I should restart from §1." | `next_required` is authoritative. If `next_required.index > 1`, earlier sections are already filled. Restarting from §1 wastes time and re-asks answered content. |
| "`next_required.heading` does not match the checklist label; I'll trust the checklist." | The doc body is the source of truth. Checklist labels can drift. Resume from `next_required.heading`. |
| "Voy a abrir el doc para confirmar qué pone en §N o cuántas secciones lleva." | Manual counting is unreliable for LLMs and drops the script's `[REQUIRED]` context. Use `next_required.index` and `next_required.heading`. |
| "El script puede estar desactualizado; leer el archivo es más seguro." | The script is deterministic within the same session. If `{f0_docs}` looks wrong, report the anomaly; do not replace deterministic state with manual reads. |

## Red Flags

- F0 content appears without a prior explicit user answer for that section.
- Multiple F0 questions appear in the same assistant message.
- An audit report appears while a doc in progress exists (`exists: true && complete: false && next_required.index > 1`).
- The assistant announces `§N` that does not match `{f0_docs}[doc].next_required.index`.
- The `Read` tool touches `docs/project/project-context-docs/*.md` without explicit user request and without an active write into that exact section.
- The assistant claims it "verified" a section by reading the doc.
