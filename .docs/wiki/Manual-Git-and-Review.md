# Git and review

Part of the [[User-Manual]]. Substrate never fetches or pushes in the background, and never rebases.

## The review pane

Git, Review Changes (or Review changes on Home). Pick the workspace or a session in the **Target** list to see its uncommitted changes as hunks.

- **Accept** or **Reject** each hunk, or write a comment. A comment on a session's hunk is sent to that session.
- Rejecting a file keeps a snapshot first, so it can be rewound.
- **Accept all and commit** stages everything and commits with the message from Source Control.
- Provenance badges show where formslot saw a slot; "Gate skipped" marks a write that was not checked; "Written by Bash, overlaps slot" marks a shell write that overlapped a slot.

## Source Control

Git, Git Status opens Source Control on the left.

- **Commit:** type a message, Ctrl+Enter commits; Commit All stages and commits everything.
- **Snapshots:** Git, Take Snapshot, and Rewind to go back.
- **Branches:** click the branch name (here or in the status bar) to create, switch or delete. A switch that would overwrite your changes is refused, names the files and offers to stash them.
- **Fetch and Pull:** Pull fast-forwards. When both sides moved, Pull changes nothing and says so; Pull with a Merge Commit merges, and is undone if it conflicts.
- **Stashes and tags:** Stash Changes... (optionally with untracked files); apply, pop or drop from the Stashes list. Create Tag... (annotated when you give a message); push a tag from the Tags list.
- **Merge conflicts:** conflicted files are under Merge Changes. Each conflict offers Accept Current Change, Accept Incoming Change and Accept Both Changes; Accept All Current and Accept All Incoming take one side for the file (a snapshot first); Mark Resolved stages it. Commit finishes the merge.
- **File history:** right-click a tab, a file or a Source Control row, Open File History. It follows renames.

## Identity, audit and pushing

Commits made from Substrate, by you or an agent, use the name and email in Preferences, Git and Identity, or your global git identity (refused when none exists). A commit that adds a trailer such as `Co-Authored-By:`, uses another identity or skipped the commit hook is flagged.

- **Push** pushes to the remote you pick.
- **Sign and Push** re-signs and cleans the unpushed commits, checks them, then fetches and pushes. History is rewritten only when you click it. Signing uses the SSH public key path you set; Substrate never reads your private key.

In a workspace you have not trusted, commits and merges skip the project's own git hooks. When the project's own git settings can start a program (an ssh command, a credential helper or a merge driver of its own), fetching, pulling, pushing and applying a stash ask you to trust the workspace first.

## Cloning

File, Clone Repo... runs `git clone` on an https or ssh address you enter.

## On Android

Git is not available on Android; it needs a desktop computer.
