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
git worktree add --no-track -b reminders .claude/worktrees/reminders origin/main
```

This creates the branch `reminders` and checks it out in `.claude/worktrees/reminders`. Without `origin/main`, the branch starts at whatever you have checked out, which may be another agent's unfinished work. `--no-track` keeps `origin/main` from becoming the new branch's upstream.

Git refuses to check out a branch that another worktree is using. Agents like to solve that with `--force`. Tell them to make a new branch instead.

Keep the main checkout clean and leave it to yourself. It's where you merge and start new worktrees.

## Pick one place for them

Left alone, an agent tends to create worktrees as siblings, such as `../sprout-reminders` and `../sprout-pr421`. That's the common convention, and git's manual does it, too. But each sibling is a new path outside the folder the agent was started in, so it asks for access every time.

I keep them in `.claude/worktrees/`, inside the repository:

```text
sprout/
├── .claude/
│   └── worktrees/
│       ├── reminders/
│       └── pr421/
└── Sources/
```

The agent already has access to this folder, so there's nothing more to grant. It's also where Claude Code puts the worktrees it creates itself, when you start a session with a name or when subagents work in isolation:

```bash
claude --worktree reminders
```

The price is checkouts nested inside your repository. Tell git to ignore them, once for all your projects:

```bash
mkdir -p ~/.config/git
echo ".claude/worktrees/" >> ~/.config/git/ignore
```

If you've set `core.excludesFile`, add the line to that file instead. Search tools that respect `.gitignore` skip the copies as well. Linters and formatters may need their own exclusion.

If you use several agents, or open worktrees in Xcode a lot, a `sprout-worktrees/` folder next to the repository works, too. Add it to `permissions.additionalDirectories` in Claude Code's settings, and you grant access only once there as well.

## Prepare the new checkout

A worktree contains only tracked files. Your `.env`, local configuration and installed dependencies aren't there, and an agent that can't build will start to improvise. Put the setup in a script and have the agent run it first. At its simplest, from inside the new worktree:

```bash
cp ../../../.env .
```

For worktrees that Claude Code creates, list such files in a `.worktreeinclude` file in the project root, and it copies them for you.

## Know what is still shared

A worktree isolates files, not everything around them:

- **Stashes.** All worktrees share one stash list, so `git stash pop` can apply another agent's changes. Have agents commit work in progress instead.
- **Git config and hooks.** `git config` in one worktree changes the setting for all of them.
- **Ports and databases.** Two development servers still want the same port, and two test runs still write to the same local database.
- **Simulators.** Two builds of an app have the same bundle identifier, so one replaces the other. Give each agent its own simulator.

Xcode names its derived data folder after the project's name and location, so each worktree gets its own. Expect a slow first build and a fuller disk.

## Write it down for the agent

`claude --worktree` and isolated subagents use `.claude/worktrees/` by default. An agent that runs `git worktree add` picks the path itself. A rule in my global `CLAUDE.md`, which Claude Code reads in every project, sends it to the same place:

```markdown
- Worktrees go in `.claude/worktrees/` inside the main checkout — e.g. `~/swift/sprout/.claude/worktrees/pr421`
```

The example path helps, because it leaves nothing to interpret.

## Review in a worktree, too

An agent that reviews a pull request reads more than the diff. It opens files by path, and in the main checkout those are the files on `main`. Fetch the pull request into a worktree and let the agent review it there:

```bash
git fetch origin pull/421/head
git worktree add --detach .claude/worktrees/pr421 FETCH_HEAD
```

## Look at it in Xcode

An Xcode window doesn't switch between worktrees. To edit alongside the agent, open the worktree as a project of its own:

```bash
xed .claude/worktrees/reminders
```

Finder hides `.claude`, so this is easier than the Open dialog. Check the branch in the toolbar, because both windows show the same project name.

For a quick look or a run in the simulator, bring the agent's commits into your main checkout instead. The open window follows, and you keep your derived data:

```bash
git switch --detach reminders
git switch main
```

The first command shows the agent's work, the second takes you back. Without `--detach`, git refuses, because the worktree is using the branch. You see only what the agent has committed.

## Merge one at a time

Worktrees don't prevent conflicts, they postpone them until you merge. Even a clean merge can break the build, when one agent renames a function and another adds a call to the old name.

Give agents tasks that touch different parts of the app. Merge one branch, update the next from `main`, run its tests again and then merge that one. The number of agents worth running is the number of branches you can review.

## Clean up

Remove the worktree once its branch is merged:

```bash
git worktree remove .claude/worktrees/reminders
git branch -d reminders
```

Git refuses to remove a worktree with modified or untracked files, and an agent shouldn't answer that with `--force`. Ignored files don't count, though. They're deleted without a warning, so rescue an edited `.env` first.

After a squash merge, `git branch -d` may complain that the branch isn't fully merged. Check that the pull request went in, then use `-D`.

If someone deleted the folder by hand, `git worktree list` marks it as prunable and `git worktree prune` clears the leftover entry.

## Learn more

- [git-worktree](https://git-scm.com/docs/git-worktree), Git documentation
- [Git Worktree Best Practices](https://www.gitworktree.org/guides/best-practices), GitWorktree.org
- [Run parallel sessions with worktrees](https://code.claude.com/docs/en/worktrees), Claude Code documentation
