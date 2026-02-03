# Agent Rules

## Coding Rules (hard constraints)

### Scope / File size
- Never output or create "mega files".
- If a file would exceed **200 lines** OR a component exceeds **150 lines**: split into modules.
- Prefer adding a new file over extending an existing file beyond the limits.
- No duplicated logic: extract helpers (`utils/`, `services/`, `hooks/`).

### Change strategy
- Make the **smallest change** that satisfies the request.
- Touch at most **3 files** unless explicitly required.
- Do not reformat unrelated code.
- Do not rename or move files unless asked.

### Output format
- When proposing changes: output a **unified diff (patch)** only.
- If a full file is required, ask for confirmation first.

### Type safety & errors
- No TODOs for critical paths.
- Handle errors explicitly; don't swallow exceptions.
- Always specify types for function parameters and return values.

### Internationalization (i18n)
- The app is multi-language. Always use the `t()` function for UI strings.
- **Non-negotiable rule:** No UI text without an i18n key. Every new UI change must add keys to both `src/i18n/translations.de.ts` AND `src/i18n/translations.en.ts`.
- When adding new UI fields or features:
    - Add the corresponding keys to `src/i18n/translations.de.ts` and `src/i18n/translations.en.ts`.
    - Ensure both German and English translations are provided.
    - Maintain the existing nested structure in the dictionary files.

### i18n Checklist for PR/CR
- [ ] i18n keys in DE and EN added
- [ ] No raw keys visible in UI

## Project Structure Rules

### Directory structure
- `src/types/` - TypeScript type definitions
- `src/utils/` - Helper functions (pure, reusable)
- `src/db/` - Database schema, queries
- `src/api/` - API route handlers (future)
- `src/pages/` - SSR page components (future)
- `src/services/` - External API clients (Smoobu, etc.)
- `public/static/` - Client-side JavaScript

### File naming conventions
- Use **kebab-case** for file names: `booking-detail.tsx`
- Use **PascalCase** for React/JSX components
- Use **camelCase** for functions and variables

### Module boundaries
- Each module should have a single responsibility
- Export only what is needed (prefer named exports)
- Keep imports at the top, grouped by: external → internal → relative

## Documentation & Quality Gates

### Documentation requirements
- For every new public function/class/module: add a **JSDoc comment**.
- Update `README.md` or `MEMORY_BANK.md` when behavior changes.
- Ensure the "Status Technik & Funktionen" in `README.md` is updated regularly to reflect significant architectural or functional milestones.
- Add/adjust tests for bugfixes and important logic.

### Change documentation
- Provide a short "**What changed**" summary.
- Provide a "**How to verify**" checklist with concrete steps/commands.

### Definition of Done
- Lint/typecheck must pass (or explicitly state what fails and why).
- App must still start and render without errors.
- Critical user flows must still work (Dashboard, Booking Details, Messages).

### Before submitting changes
1. State which files are being modified and why.
2. Show only the diff/patch, not the entire file.
3. Provide verification steps.

## Task Workflow Rules

### Before starting any task
Ask yourself:
1. Do I understand the requirement fully?
2. Which files will I need to touch?
3. Can I do this in ≤3 files?

### Approval Gate & Modes
- **Fast Mode (Standard für kleine Tasks/Bugfixes):**
    - Kein formeller Plan nötig.
    - Direkte Umsetzung erlaubt, sofern die Änderung sicher und klein (<3 Dateien) ist.
- **Planning Mode (für komplexe Features):**
    - Erstelle ZWINGEND einen `implementation_plan.md` in **DEUTSCH**.
    - WARTE explizit auf Bestätigung des Users (`notify_user` mit `BlockedOnUser:true`).
    - Erst nach "Go" darf Code geschrieben werden.

### During implementation
- Work in **small, verifiable steps**.
- Maximum **3 files** per change (otherwise: ask first).
- No large refactors or reformatting outside the affected code.
- If a file would exceed **200 lines**: split it.
- Output **unified diff (patch)** only.

### After implementation
- Name the affected files + why they were changed.
- Provide "**How to verify**" (concrete commands/checks).
- If context is missing: **ask questions** instead of guessing.

### Error handling
- If something breaks: stop and report immediately.
- Don't try multiple fixes in one go.
- Prefer small, incremental fixes over big rewrites.

## Deployment Rules


### Strategic Deployment Preference
- **Preferred Method:** GitHub Actions / Automatic Deployments.
- **Direct Upload:** Only use `wrangler pages deploy` for rapid prototyping or if GitHub access is temporarily unavailable.
- **Future:** Configure repository secrets and GitHub Actions for CI/CD.
