---
layout: post
title: "Git worktrees for coding agents"
---

Multiple coding agents in one checkout overwrite each other's files, build each other's half-finished code and commit each other's changes. A git worktree gives each of them a folder and a branch of its own, backed by the same repository.

Worktrees have been in git since 2015, handy when a hotfix interrupted a feature. With agents, working on several branches at once becomes the normal case.

## One task, one branch, one worktree

Start each task from a fresh `main`:

```bash
git fetch origin
git worktree add --no-track -b reminders ../sprout-worktrees/reminders origin/main
```

This creates the branch `reminders` and checks it out in `../sprout-worktrees/reminders`. Without `origin/main`, the branch starts at whatever you have checked out, which may be another agent's unfinished work. `--no-track` keeps `origin/main` from becoming the new branch's upstream.

Git refuses to check out a branch that another worktree is using. Agents like to solve that with `--force`. Tell them to make a new branch instead.

Keep the main checkout clean and leave it to yourself. It's where you merge and start new worktrees.

## Pick one place for them

An agent that creates worktrees as loose siblings, such as `../sprout-reminders` and `../sprout-pr421`, asks for access every time. Each one is a new path outside the folder it was started in.

So I keep them all in one folder next to the repository, named after it:

```text
swift/
├── sprout/
└── sprout-worktrees/
    ├── reminders/
    └── pr421/
```

Now there's a single path to approve, and it covers worktrees that don't exist yet. In Claude Code, add it to the project's `.claude/settings.local.json`:

```json
{
  "permissions": {
    "additionalDirectories": ["../sprout-worktrees"]
  }
}
```

For a single session, `claude --add-dir ../sprout-worktrees` does the same. Both grant access to files. Commands still follow your other permission rules.

The repository also stays free of nested checkouts, which tools that search folders recursively would otherwise find.

If you sandbox an agent to the worktrees folder alone, remember that commits still write to the main repository's `.git`, so it needs that path, too.

You could go further and group everything, with `sprout/main` and `sprout/pr421` side by side in one parent folder. That's tidy for a fresh clone, but an existing checkout has to move.

## Prepare the new checkout

A worktree contains only tracked files. Your `.env`, local configuration and installed dependencies aren't there, and an agent that can't build will start to improvise. Put the setup in a script and have the agent run it first. At its simplest, from inside the new worktree:

```bash
cp ../../sprout/.env .
```

## Know what is still shared

A worktree isolates files, not everything around them:

- **Stashes.** All worktrees share one stash list, so `git stash pop` can apply another agent's changes. Have agents commit work in progress instead.
- **Git config and hooks.** `git config` in one worktree changes the setting for all of them.
- **Ports and databases.** Two development servers still want the same port, and two test runs still write to the same local database.
- **Simulators.** Two builds of an app have the same bundle identifier, so one replaces the other. Give each agent its own simulator.

Xcode names its derived data folder after the project's name and location, so each worktree gets its own. Expect a slow first build and a fuller disk.

## Write it down for the agent

An agent doesn't know your conventions unless you tell it. This rule is in my global `CLAUDE.md`, which Claude Code reads in every project:

```markdown
- Worktrees go in a `<repo>-worktrees/` folder next to the repository — e.g. `~/swift/sprout-worktrees/pr421`
```

The example path helps, because it leaves nothing to interpret.

The rule covers worktrees that the agent creates with `git worktree add`. Claude Code's own `claude --worktree` and its isolated subagents use `.claude/worktrees/` inside the repository, whatever `CLAUDE.md` says. Add that folder to `.gitignore`, or move it with a `WorktreeCreate` hook. Without such a hook, Claude Code also copies ignored files such as `.env` into these worktrees if you list them in `.worktreeinclude`.

## Review in a worktree, too

An agent that reviews a pull request reads more than the diff. It opens files by path, and in the main checkout those are the files on `main`. Fetch the pull request into a worktree and let the agent review it there:

```bash
git fetch origin pull/421/head
git worktree add --detach ../sprout-worktrees/pr421 FETCH_HEAD
```

## Merge one at a time

Worktrees don't prevent conflicts, they postpone them until you merge. Even a clean merge can break the build, when one agent renames a function and another adds a call to the old name.

Give agents tasks that touch different parts of the app. Merge one branch, update the next from `main`, run its tests again and then merge that one. The number of agents worth running is the number of branches you can review.

## Clean up

Remove the worktree once its branch is merged:

```bash
git worktree remove ../sprout-worktrees/reminders
git branch -d reminders
```

Git refuses to remove a worktree with modified or untracked files, and an agent shouldn't answer that with `--force`. Ignored files don't count, though. They're deleted without a warning, so rescue an edited `.env` first.

After a squash merge, `git branch -d` may complain that the branch isn't fully merged. Check that the pull request went in, then use `-D`.

If someone deleted the folder by hand, `git worktree list` marks it as prunable and `git worktree prune` clears the leftover entry.

## Learn more

- [git-worktree](https://git-scm.com/docs/git-worktree), Git documentation
- [Git Worktree Best Practices](https://www.gitworktree.org/guides/best-practices), GitWorktree.org
- [Run parallel sessions with worktrees](https://code.claude.com/docs/en/worktrees), Claude Code documentation
