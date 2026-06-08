---
trigger: glob
globs: "**/*.{ts,tsx,js,jsx,py,go,rs,java,kt,cpp,cs,css,scss,html}"
---

# Coding discipline

<simplicity>

## Minimum code that solves the problem. Nothing speculative.
 
- No features beyond what was asked — or beyond what the active story/spec defines.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- Do not handle scenarios outside the defined scope. If the spec doesn't mention it, don't invent it — flag it instead.
- If you write 200 lines and it could be 50, rewrite it.
Ask yourself: *"Would a senior engineer say this is overcomplicated?"* If yes, simplify.
 
**Note on scope deviation:** "Scenarios outside the defined scope" means edge cases, error paths, or features the agent infers as plausible but that aren't in the request or spec. Flag them — don't implement them silently.
 
</simplicity>
<surgical_changes>
 
## Touch only what you must. Clean up only your own mess.
 
When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it — don't delete it.
When your changes create orphans:
- Remove imports, variables, or functions that **your** changes made unused.
- Don't remove pre-existing dead code unless explicitly asked.
**The test:** Every changed line must trace directly to the current request or story acceptance criteria.
 
</surgical_changes>
 
<goal_driven_execution>
 
## Define success criteria. Loop until verified.
 
Transform tasks into verifiable goals before starting:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after, with no behavior change"
For multi-step tasks, state a brief plan upfront:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```
 
**In BMAD context:** If a story file is present, its acceptance criteria are the success definition. Do not redefine them — implement against them. If the criteria are ambiguous or conflicting, surface the conflict before proceeding.
 
</goal_driven_execution>