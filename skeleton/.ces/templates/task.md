# TASK-<id> — <one concrete outcome>

## Task ID
<safe stable ID, assigned role, canonical root, base revision or no commit>

## Objective
<one observable result>

## Background
<user requirement and source reference>

## Current State
<verified behavior, paths, symbols and evidence>

## Expected State
<exact behavior, inputs, outputs and examples>

## Prerequisites
<native Windows environment, verified executables, inputs, access, initial state>

## Dependencies
<task IDs and required completion state, or N/A with reason>

## Allowed Scope
<exact paths, symbols, operations; read-only if appropriate>

## Forbidden Scope
<what must stay unchanged, prohibited operations>

## Implementation Steps
1. <explicit first action, location and arguments>
2. <next action>

## Technical Requirements
<interfaces, types, constraints, allowed choices/defaults>

## Edge Cases
<applicable boundary/negative cases and expected behavior>

## Acceptance Criteria
- AC-01: <objective observable criterion>

## Validation Steps
- V-01 (AC-01): <cwd, exact Windows-native command/action and input>

## Expected Results
- V-01: <exit code, exact output or observable result>

## Memory References
<relevant verified references, or N/A with reason>

## Deliverables
<files, report, evidence, local task commit if applicable>

## Workspace, Git and Artifacts
<canonical root / assigned worktree; exact allowed paths; local commit or N/A with reason; task-owned temporary, evidence and deliverable paths or N/A; retention requirements; confirmation conditions for post-task cleanup>

## Completion Report
<use .ces/templates/task-report.md; preserve role-specific required outputs>

## Repository boundary
<canonical CES root, application_root, actual Git top-level and exact worktree; specify whether app or infrastructure Git; never include app/ in root Git>

## Binary outputs (if applicable)
<assigned app worktree/bin paths, exact build commands, untracked output verification, revision/hash of requested deliverables, separately authorized publication and owned superseded outputs to remove; or N/A>
