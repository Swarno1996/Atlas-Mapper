# Unify: from a map to one knowledge base

The method for turning a map into one knowledge base. It was first used to build Design Atlas, and works for any domain: engineering guidelines, support playbooks, sales methods, team handbooks, skill libraries.

## 1. Know what each source is

Before merging rules, write one line per source on its nature. Sources of different kinds must not be merged as equals:

| Kind | Example | Use it for |
|---|---|---|
| Philosophy or taste | a short principles document | direction, priorities |
| Discipline or method | a step by step workflow | process |
| Rule set or checklist | compliance guidelines | the floor everything must pass |
| Database or catalog | lists of styles, fonts, templates | facts to look up, never a direction to adopt |
| Kit or toolchain | scripts, assets, generators | optional tools, kept out of the rules |

Most confusion comes from treating a catalog as advice or a kit's house style as a universal rule.

## 2. Design the modules

From `overlap.md`, group concepts into 8 to 20 topic modules. Write an ownership table: concept, owner module. Every concept appears once. A router file (the SKILL.md or README of the result) says which modules to load for which request.

## 3. Walk every rule

For each source, read its rules (start with the concepts it shares with others) and classify each one:

| Class | Action |
|---|---|
| Duplicate | already in the owner module in compatible terms; skip it |
| New | add to the owner module with the next rule ID |
| Different | same question, incompatible answers; decide (step 4) and keep one |
| Out of scope | not what the result is for; skip |

Write rules in your own words, short and testable. Keep exact values (numbers, names, thresholds) where they matter.

## 4. Decide differences

Read `tensions.md`, then search the sources for the remaining disagreements you noticed while reading. For each real one:

1. State both positions in one line each.
2. Decide from the user's goal and context. If the choice is a matter of the user's taste, ask.
3. Prefer a rule that keeps the valid reason behind both positions (for example: "required feedback, but on an inner layer so the target does not move").
4. Write only the decided rule into the owner module.

Keep the decision log in your working notes. Include it in the deliverable only if the user wants it.

## 5. Add a precedence order

Even a clean knowledge base meets new collisions: user requests, project conventions, learned preferences. Write one ladder that resolves them, for example:

1. Safety and accessibility floor
2. The user's explicit words
3. The project's own decisions
4. Preferences learned from the user's corrections
5. Context or mode rules
6. Module defaults
7. Catalog facts

## 6. Make it learn

Add a place where the user's corrections become rules that outrank the defaults (a `TASTE.md`, `PREFERENCES.md` or similar), with the reason for each rule recorded and confirmed by the user.

## 7. Verify

- Every rule ID is defined once.
- Every cross reference points at a rule that exists.
- No module restates another module's concept.
- Map the result against the original sources once more: every shared concept should now have one owner, and nothing important should show up only in the sources.
- Scan for hidden characters before publishing.

## 8. Credit and license

Record which sources the result draws on and keep their license files. MIT and Apache 2.0 sources can both feed an Apache 2.0 result; check other licenses before reusing text.
