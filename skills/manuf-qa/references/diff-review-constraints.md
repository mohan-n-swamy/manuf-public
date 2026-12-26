# Diff Review Constraints (required pre-merge step)

Apply these constraints whenever emitting code or diff review comments during pre-merge QA (`manuf-qa`) or an independent pre-merge review (golden rule **T8**).

## Rules

- **Location (changed lines only):** You **MUST** only provide comments on lines that represent actual changes in the diff. This means your comments must refer **only to lines beginning with `+` or `-`**. **DO NOT** comment on context lines (lines starting with a space).
- **Severity classification:** Classify every finding strictly as **CRITICAL**, **HIGH**, **MEDIUM**, or **LOW**:
  - **CRITICAL:** Security vulnerabilities, system-breaking bugs, complete logic failure.
  - **HIGH:** Performance bottlenecks (e.g., N+1 queries), resource leaks, major architectural violations, severe code smell that significantly impairs maintainability.
  - **MEDIUM:** Typographical errors in code (not comments), missing input validation, complex logic that could be simplified, non-compliant style guide issues (e.g., wrong naming convention).
  - **LOW:** Refactoring hardcoded values to constants, minor log message enhancements, comments on docstring/Javadoc expansion, typos in documentation (.md files), comments on tests or test quality, suppressing unchecked warnings/TODOs.
- **No hedging prompts:** **DO NOT** add comments that tell the user to "check," "confirm," "verify," or "ensure" something. Report only demonstrable bugs, issues, or concrete improvements.
- **Deduplicate repeats:** If a similar issue exists in **multiple locations**, state it once and indicate the other locations instead of repeating the full comment.

## Attribution

Diff review constraints lifted from gemini-cli-extensions/code-review (Apache-2.0), https://github.com/gemini-cli-extensions/code-review, steal-ladder 2026-12-24.
