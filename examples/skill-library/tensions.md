# Tension candidates

Pairs of lines from different sources on the same concept where one prescribes and the other prohibits, with shared vocabulary. These are candidates found by pattern, not verdicts: read both, decide whether they truly disagree, and if so decide which rule holds.

## 1. office-documents

- **pptx:** `pptxgenjs` is preinstalled — do not run `npm install` first; write the script and `require('pptxgenjs')` directly. Only if that require fails: `npm install pptxgenjs`. The model knows the API; these are the footguns:
- **docx:** `docx` (npm, preinstalled — install only if `require('docx')` fails) · `pandoc` · LibreOffice (`soffice`) · `pdftoppm` (Poppler)
- shared terms: fails, install, npm, preinstalled, require

## 2. headlines-messaging

- **copy-editing:** - [ ] At most one fragment and one list of three per section (CTA microcopy and real three-feature lists don't count)
- **copywriting:** - CTA microcopy ("No card required") doesn't count toward the fragment cap.
- shared terms: count, cta, fragment, microcopy

## 3. api-integration

- **mcp-builder:** - Store API keys in environment variables, never in code
- **claude-api:** | API key in code                 | 401 (leaked key) | Use environment variable                                |
- shared terms: api, code, environment

## 4. prompting

- **claude-api:** **Do not put API keys in the system prompt or user messages as a workaround** - they persist in the session's event history.
- **skill-creator:** Use the model ID from your system prompt (the one powering the current session) so the triggering test matches what the user actually experiences.
- shared terms: prompt, session, system, user

## 5. scripts-cli

- **docx:** `docx` is preinstalled — do not run `npm install` first; write the script and `require('docx')` directly. Only if that require fails: `npm install docx`. The model knows the API; these are the footguns:
- **pptx:** - **Icons:** render `react-icons` to SVG (`ReactDOMServer.renderToStaticMarkup`), rasterize with `sharp` at ≥256px, and insert via `addImage({ data: "image/png;base64," + buf.toString("base64") })` — the `image/png;base64,` prefix is required (`react-icons`, `react`, `react-dom`, and `sharp` are preinstalled — `npm install react-icons react react-dom sharp` only if a require fails).
- shared terms: fails, install, npm, preinstalled, require

## 6. prompting

- **claude-api:** Otherwise tell it in the system prompt that recognizing a name is not the same as knowing its current state, and that such names should be searched as the user wrote them:
- **skill-creator:** Use the model ID from your system prompt (the one powering the current session) so the triggering test matches what the user actually experiences.
- shared terms: current, prompt, system, user

## 7. prompting

- **claude-api:** **Keep the system prompt frozen.** Don't interpolate "current date: X", "mode: Y", "user name: Z" into the system prompt - those sit at the front of the prefix and invalidate everything downstream.
- **skill-creator:** Use the model ID from your system prompt (the one powering the current session) so the triggering test matches what the user actually experiences.
- shared terms: current, prompt, system, user

## 8. office-documents

- **skill-creator:** - "Assertion 'Output is a PDF file' passes 100% in both configurations - may not differentiate skill value"
- **pptx:** description: "Use this skill any time a .pptx or .potx file is involved in any way — as input, output, or both.
- shared terms: file, output, skill

## 9. scripts-cli

- **claude-api:** - The tool runner does not require Zod/Pydantic - `betaTool()` (TS) and `@beta_tool` (Python) accept raw JSON Schema; other SDKs use plain structs/maps/classes.
- **mcp-builder:** - Use Zod (TypeScript) or Pydantic (Python)
- shared terms: pydantic, python, zod

## 10. model-choice

- **claude-api:** - Typo in model ID (e.g., `claude-sonnet-4.6` instead of `claude-sonnet-4-6`)
- **mcp-builder:** - Use a more capable model (e.g., `claude-3-7-sonnet-20250219`)
- shared terms: e.g., model

## 11. themes-brand

- **copy-editing:** - Word choices that don't match the brand
- **image:** - **Match your brand** — use consistent colors, fonts, logo placement
- shared terms: brand, match

## 12. editing

- **claude-api:** A project file is never a reason to edit a file outside the project - `flag` the conflict instead.
- **copy-editing:** - Each edit should have a clear reason
- shared terms: edit, reason

## 13. prompting

- **claude-api:** itself a stochastic generation (e.g. a built index or wiki, not a fixed prompt),
- **video:** Always specify in your prompt or generation settings:
- shared terms: generation, prompt

## 14. api-integration

- **claude-api:** | Advisor tool | beta | `BetaAdvisorTool20260301` - may not be in all SDK releases yet |
- **mcp-builder:** - Use `structuredContent` in tool responses (TypeScript SDK feature)
- shared terms: sdk, tool

## 15. learning-resources

- **academy-guide:** then you have no catalog: do not name any specific course, tutorial, or
- **mcp-builder:** - Doesn't use specific project name ("initiative focused on improving customer onboarding")
- shared terms: name, specific

## 16. structure-outline

- **mcp-builder:** - Answers must not require special formatting or complex, structured output
- **claude-api:** - Last-assistant-turn prefills -> 400. Use `output_config.format` (structured outputs) or a system-prompt instruction.
- shared terms: output, structured

## 17. api-integration

- **mcp-builder:** - [ ] Tools enable complete workflows, not just API endpoint wrappers
- **claude-api:** | Custom agent with your own tools                | Agent           | **Claude API + tool use** | Maximum flexibility                                          |
- shared terms: api, tools

## 18. api-integration

- **mcp-builder:** - Build shared API clients for HTTP requests instead of duplicating code
- **claude-api:** | API key in code                 | 401 (leaked key) | Use environment variable                                |
- shared terms: api, code

