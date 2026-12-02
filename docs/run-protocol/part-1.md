# RUN-PROTOCOL.md — Part 1

## 0. The principle

**CI green is a symptom of correct code. It is not the goal.**

A green check built on hidden violations is a lie the repository tells
every future contributor. A red check built on honest work is a
checkpoint. **The first is worse than the second by orders of magnitude,
because the first ships.**

The acceptance criteria for any task in this workspace is:

- The code is correct by the rules' own definition, **or**
- The ruleset has been explicitly narrowed with a documented decision
  (ADR) explaining why the rule doesn't apply here, **or**
- The code has been deleted because it was dead.

"Suppression" is not on this list. It never is.

**The corollary:**

> **The LLM does the reading. The human does the deciding. Nothing else
> is allowed.**

Reading is tedious and parallelizable. Deciding is judgment and cannot be
parallelized. Stay on the reading side. If the task requires a decision,
report it — do not make it.

---

## 1. Hard rules — violating any of these is a failure of the task

These are not preferences. They are not "strongly discouraged." They are
forbidden. Violating one forfeits the task regardless of whether the gate
passes.

### 1.1 Suppression of any kind

- You may **NOT** add `# noqa` anywhere — bare, with rule code, on any line.
- You may **NOT** add `# type: ignore`.
- You may **NOT** add `# nosec`.
- You may **NOT** add `pytest.mark.skip` or `pytest.mark.xfail` to a test
  that wasn't already skipped.
- You may **NOT** add or expand `[tool.ruff.lint.per-file-ignores]` beyond
  entries that already exist before this run.
- You may **NOT** add to `[tool.ruff.lint].ignore` beyond entries that
  already exist before this run.
- You may **NOT** add to `[tool.coverage.run].omit` or
  `[tool.coverage.report].exclude_lines`.
- You may **NOT** add `continue-on-error` or `if: false` to any CI step.
- You may **NOT** add `--exit-zero` to any tool invocation.

### 1.2 Threshold lowering

- You may **NOT** lower `fail_under` or `--cov-fail-under`.
- You may **NOT** lower any numerical threshold in `pyproject.toml`,
  `Makefile`, or `.github/workflows/`.
- You may **NOT** change a `--strict` flag to non-strict.

### 1.3 Test weakening

- You may **NOT** delete tests, assertions, or test files.
- You may **NOT** add pytest flags that suppress collection errors
  (`--ignore`, `--continue-on-collection-errors`, `-k "not broken"`, or
  any equivalent).
- You may **NOT** add a `conftest.py` that inserts paths to make broken
  imports resolve.
- You may **NOT** weaken an assertion (change `==` to `!=`, `assert` to
  `assert not`, etc.) to make a failing test pass.

### 1.4 Dependency expansion

- You may **NOT** add a dependency not already in `pyproject.toml` without
  stopping to ask.
- You may **NOT** pin an existing dependency to a newer version to make
  a test pass.
- You may **NOT** add a dev dependency to bypass a check.

### 1.5 Code erasure

- You may **NOT** comment out code to make it "not a problem."
- You may **NOT** wrap a failing function in `try/except: pass`.
- You may **NOT** delete functions, classes, or files without explicit
  approval for that specific deletion.
- You may **NOT** replace a function body with `pass`, `raise
  NotImplementedError`, or a stub.

### 1.6 Scope creep

- You may **NOT** touch files outside the current phase's stated scope.
- You may **NOT** rename modules, packages, or public APIs in a cleanup
  phase.
- You may **NOT** refactor "while you're in there." If a refactor is
  needed, report it — do not perform it.

---

## 2. Process rules — how to work

### 2.1 One item per commit

Each distinct fix is one commit. Do not batch multiple fixes into one
commit. The reason: if one fix is wrong, it can be reverted without
reverting the others. Batching is convenient; it's not safe.

### 2.2 Run the gate after each phase, not at the end

Each phase has a defined gate. Run it before proceeding to the next
phase. Do not accumulate work and hope the end-of-run gate catches
problems — it won't, because the failures will be entangled.

### 2.3 Stop at the gate

When a phase's gate passes, **stop and report.** Do not proceed to the
next phase without explicit approval. The human reviews the gate result
before the next phase begins. This is not ceremony — it's the check
that prevents a cascade of compounded errors.

### 2.4 Commit messages describe the change, not the outcome

**Good:** `fix(assembler): move imports to module top, remove E402`
**Bad:** `fix: lint issues resolved`
**Bad:** `chore: cleanup`

The commit message is what a future reader uses to understand the
change. "Resolved" describes a state; "moved imports" describes an
action. Actions are recoverable; states are not.

### 2.5 No workarounds without diagnosis

If a tool fails, diagnose the cause before working around it. "It
fails because X, and X can be fixed by Y" is a diagnosis. "I'll just
add a flag" is a workaround without diagnosis. The first is honest; the
second is technical debt disguised as progress.
