# Vibe Coding Prompt Cheat Sheet

Reusable templates for Cursor. One task per prompt — copy, fill in the brackets, paste into chat.

---

## Core format (use every time)

```markdown
**Context:** [What exists today, who it's for, stack if known]

**Task:** [One specific thing to build or change right now]

**Constraints:** [Tech limits, things to avoid, scope boundaries]

**Output:** [What you want back — plan only, one file, full feature, etc.]
```

| Section      | Prevents |
|--------------|----------|
| Context      | Generic, wrong-stack output |
| Task         | Scope creep in a single prompt |
| Constraints  | Unwanted dependencies, style drift |
| Output       | Agent jumping straight to code when you wanted a plan |

---

## Vibe layer (UI / experience)

Add when *feel* matters, not just function:

```markdown
**Vibe:**
- Mood: [calm / playful / professional / retro / etc.]
- Reference: [link, screenshot, or "like Notion sidebar but darker"]
- Must feel: [fast, minimal, friendly, dense, etc.]
- Must NOT feel: [corporate, cluttered, childish, etc.]
```

---

## Filled example

```markdown
**Context:** Empty repo. I want a personal "fun zone" web app — a place to drop small experiments.

**Task:** Build a landing page with a title, short tagline, and 3 cards linking to future mini-apps.

**Constraints:** Next.js + Tailwind. No backend yet. Mobile-first. Keep it one page.

**Vibe:**
- Mood: cozy late-night hacker den
- Reference: soft dark mode, subtle glow on hover
- Must feel: inviting, not intimidating
- Must NOT feel: like a SaaS marketing page

**Output:** Plan first (files + approach). Wait for my OK before coding.
```

---

## Plan-then-execute wrapper (recommended default)

```markdown
Before touching any code:
1. Propose a short plan (files, approach, risks)
2. Wait for my approval

Then implement only what we agreed on.
```

---

## Cursor tips

1. **Point at context** — `@folder`, `@file`, or `@Docs` so the agent sees real code.
2. **Plan-then-execute** — start in Plan mode or use the wrapper above.
3. **One vertical slice** — one feature per prompt, not "build the whole app."
4. **Iteration phrase** — after first output: *"Closer, but make the spacing looser and buttons feel more tactile."*
5. **Debug block** — paste error + what you clicked + expected vs actual.

---

## Patterns by situation

### New feature

```markdown
**Context:** [project purpose + stack]
**Task:** [single feature]
**Constraints:** [deps, files to avoid, style rules]
**Vibe:** [optional — UI/UX feel]
**Output:** Plan → implement → tell me how to run and test
```

### Refine by feel (second prompt)

```markdown
Keep the structure. Change only:
- [specific UI element or behavior]
- Make it feel more [adjective]
- Like [reference] but [difference]
Run it and show me what changed.
```

### Fix a bug

```markdown
**Context:** [@relevant files]
**Task:** Fix [error or broken behavior]
**Constraints:** Minimal diff; don't refactor unrelated code
**Output:** Root cause in one sentence, then the fix, then how to verify
```

---

## Rules of thumb

- **One task per prompt** — "auth flow" not "entire social network"
- **Be concrete** — "3 cards in a grid" beats "nice layout"
- **Say what to skip** — often as important as what to build
- **Review diffs** — vibe coding is fast iteration, not blind trust
- **Production** — add tests/review when stakes rise; don't ship code you don't understand

---

## Workflow

```
describe (4-part prompt) → plan/approve → agent builds → run & look → refine vibe → plan again
```
