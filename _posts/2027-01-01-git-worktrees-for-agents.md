---
layout: post
title: "Git worktrees for coding agents"
---

Two coding agents in one checkout overwrite each other's files, build each other's half-finished code and commit each other's changes. A git worktree gives each of them a folder and a branch of its own, backed by the same repository.

Worktrees have been in git since 2015. I used to reach for one when a hotfix interrupted a feature. With agents, working on several branches at once becomes the normal case.

## One task, one branch, one worktree

Start each task from a fresh `main`:

```bash
git fetch origin
git worktree add --no-track -b reminders ../sprout-reminders origin/main
```

This creates the branch `reminders` and checks it out next to the main checkout, in `../sprout-reminders`. Without `origin/main`, the branch starts at whatever you have checked out, which may be another agent's unfinished work. `--no-track` keeps `origin/main` from becoming the new branch's upstream.

Git refuses to check out a branch that another worktree is using. Agents like to solve that with `--force`. Tell them to make a new branch instead.

Keep the main checkout clean and leave it to yourself. It's where you review, merge and start new worktrees.

## Pick one place for them

The usual advice is to put worktrees next to the repository, named after project and branch, and never inside it. Tools that search folders recursively would find every file twice.

Claude Code does put them inside, in `.claude/worktrees/`:

```bash
claude --worktree reminders
```

That works if you add the folder to `.gitignore`. Either place is fine, but choose one, so that you and your agents know where to look.

## Prepare the new checkout

A worktree contains only tracked files. Your `.env`, local configuration and installed dependencies aren't there, and an agent that can't build will start to improvise. Put the setup in a script and have the agent run it first.

For ignored files, Claude Code reads a `.worktreeinclude` file in the project root and copies what it lists into each worktree it creates:

```text
.env
Config/Local.xcconfig
```

## Know what is still shared

A worktree isolates files, not everything around them:

- **Stashes.** All worktrees share one stash list, so `git stash pop` can apply another agent's changes. Have agents commit work in progress instead.
- **Git config and hooks.** `git config` in one worktree changes the setting for all of them.
- **Ports and databases.** Two development servers still want the same port, and two test runs still write to the same local database.
- **Simulators.** Two builds of an app have the same bundle identifier, so one replaces the other. Give each agent its own simulator.

Xcode names its derived data folder after the project's name and location, so each worktree gets its own. Expect a slow first build and a fuller disk.

## Write it down for the agent

An agent doesn't know your conventions unless you tell it. I added a rule to my global `CLAUDE.md`, which Claude Code reads in every project:

<!-- TODO: Michael's worktree rule from ~/.claude/CLAUDE.md goes here. -->

## Merge one at a time

Worktrees don't prevent conflicts, they postpone them until you merge. Even a clean merge can break the build, when one agent renames a function and another adds a call to the old name.

Give agents tasks that touch different parts of the app. Merge one branch, update the next from `main`, run its tests again and then merge that one. The number of agents worth running is the number of branches you can review.

## Clean up

Remove the worktree once its branch is merged:

```bash
git worktree remove ../sprout-reminders
git branch -d reminders
```

Git refuses to remove a worktree with modified or untracked files, and an agent shouldn't answer that with `--force`. Ignored files don't count, though. They're deleted without a warning, so rescue an edited `.env` first.

After a squash merge, `git branch -d` may complain that the branch isn't fully merged. Check that the pull request went in, then use `-D`.

If someone deleted the folder by hand, `git worktree list` marks it as prunable and `git worktree prune` clears the leftover entry.

## Learn more

- [git-worktree](https://git-scm.com/docs/git-worktree), Git documentation
- [Git Worktree Best Practices](https://www.gitworktree.org/guides/best-practices), GitWorktree.org
- [Run parallel sessions with worktrees](https://code.claude.com/docs/en/worktrees), Claude Code documentation
