# Migration Proposal: Modernizing Version Control at NexusFlow AI

**To:** Engineering Leadership & Development Pod Staff
**From:** Mohamed Salah, Configuration Management Analyst
**CC:** Elena Rostova, Principal Configuration Manager
**Date:** 23 December 2026

---

## Executive Summary

We propose moving the development pod from its legacy **centralized** version control system to **Git**, a **distributed** system, with **GitHub** as the shared home for our code. **Version control** is a record of every change to a project's files: who made it, when and why.

Today, people block or overwrite each other's work and releases are delayed. With the new workflow using **Git**:

- **Fewer bottlenecks:** each developer works on a separate branch, without locking others out.
- **Less risk of lost work:** changes are saved locally as commits, then shared to GitHub.
- **Steadier releases:** finished features are combined and tested before they reach the released version.
- **One standard:** the pod follows the same **Software Development Lifecycle (SDLC)** practices as the rest of the company. The SDLC is the path software takes from idea through coding, testing, release and maintenance.

**Git** is the tool on your computer; **GitHub** is the website where we collaborate. A **repository** is a project's files together with their history.

**GitHub** provides the shared remote location where the team can publish work and collaborate. This migration will reduce avoidable delays, make changes easier to track and recover, and align the pod with the company's SDLC standards.

**Decision requested:** approve the migration, name an owner from the pod, and set aside time for training and a trial conversion of the old repository. We keep the old system read-only as a reference after the switch.

The **Software Development Lifecycle (SDLC)** is the process a team follows to plan, build, test, release, and maintain software. A consistent Git workflow supports that lifecycle by making code changes traceable and reviewable.


## Centralized vs. Distributed Version Control

A **centralized** system keeps the project history on one central server. In a **distributed** system such as Git, each developer's copy (a **clone**) normally holds the full history.

| Team headache | Centralized system (today) | Git: distributed (proposed) | Benefit to us |
|---|---|---|---|
| **Working without a connection** | Saving a version usually needs the server | Commit, view history and create branches locally | **Offline work** |
| **Waiting on everyday tasks** | Many actions depend on the network | Most actions run on your own computer | **Faster performance** |
| **Server outage or lost history** | Shared work on history stops; without backups, history can be lost | Local work continues, and clones hold extra copies of the history | **No single point of failure** for history |
| **Stepping on each other's toes** | File locks or a shared line of work can block others | Each task has its own branch | **Parallel work** |
| **Delayed releases** | Unfinished or unchecked changes can reach shared code | Pull requests on GitHub allow review before merging | **Steadier releases** |

> **Note:** Git does not prevent every **conflict** (two people changing the same lines), and clones are not a full backup. Clear branch rules, testing and regular pushing are still needed.

## Git vs. GitHub

**Git** is the version control tool that runs on your computer and tracks your code. **GitHub** is the cloud platform we use at NexusFlow AI for collaboration, code reviews and remote storage.

| Question | Git (the tool) | GitHub (the platform) |
|---|---|---|
| **What is it?** | A version control program | A website that hosts Git repositories |
| **Where does it run?** | On your computer | In the cloud, on GitHub's servers |
| **How do you use it?** | Commands in a terminal, such as `git commit` | A web browser, plus Git to send and receive work |
| **What does it do?** | Tracks changes, commits, branches and history | Stores the shared copy and handles pull requests, discussions and permissions |
| **What do we use it for?** | Saving and organising your own work | Sharing, reviewing and combining the team's work |
| **Needs internet?** | No, for everyday local work | Yes |

**command line interface (CLI)**, also called the **terminal**, is a window where you type instructions instead of clicking buttons.

> **In short:** Git manages your versions; GitHub is where the team shares them. You can use Git without GitHub, but our pod will use both.

 
## The Git File Lifecycle

Git moves each change through three stages before it becomes part of your project's history. The arrows show how to move forward and how to step back.

```
Working copy  --- git add --->  Staging area  --- git commit --->  Commit
     ^                            |      ^                           |
     +--- git restore --staged ---+      +- git reset --soft HEAD~1 -+
     |                                                               |
     +-------------- git restore --source=<Commit ID> ---------------+
```

| Stage | Its role | Everyday comparison |
|---|---|---|
| **1. Working copy** | The files in your project folder that you open and edit | Items on your desk |
| **2. Staging area** | Holds the exact changes chosen for the next snapshot, so related work stays together | Items placed in a box |
| **3. Commit** (local repository) | A permanent snapshot in the history on your computer | The box sealed, labelled and shelved |

### What each arrow does

| Command | Move | What happens |
|---|---|---|
| `git add <file>` | Working copy → Staging area | Selects your change for the next commit |
| `git commit -m "message"` | Staging area → Commit | Saves the selected changes |
| `git restore --staged <file>` | Staging area → Working copy | Unselects the file; your edits stay |
| `git reset --soft HEAD~1` | Commit → Staging area | Undoes your last commit; its changes stay staged |
| `git restore --source=<Commit ID> <file>` | Commit → Working copy | Brings back the file as it was in that commit; the history does not change |

**Be careful:**

- `git restore --source=<Commit ID> <file>` overwrites your uncommitted edits to that file, and Git may not be able to recover them.
- Use `git reset` only on commits you have **not pushed**. For a commit already on GitHub, run `git revert <Commit ID>`, which adds a new commit that reverses it.

>**Note**: Every time you commit, Git gives that snapshot its own ID, called the **Commit ID**. Git creates it with a method called **SHA-1**, which by default turns the commit's contents and details into a `40-character code`. You will usually see just the first few characters, such as `a1b2c3d`. The ID identifies the commit, but it does not hide or encrypt your files.


## Daily Git Workflow (Cheat Sheet)

> **Note:** modern Git recommends `git switch` for changing branches. It was added in Git 2.23 as a clearer alternative to `git checkout`, which also does other jobs such as restoring files. This sheet uses `git checkout`, which works on both old and new versions. If you have Git 2.23 or later, you can use `git switch <branch-name>` in place of `git checkout <branch-name>`, and `git switch -c <branch-name>` in place of `git checkout -b <branch-name>`.

### Quick reference

| Goal | Command |
|---|---|
| Move to a branch | `git checkout <branch-name>` |
| Create a branch and move to it | `git checkout -b <branch-name>` |
| Retrieve updates safely | `git pull --rebase` |
| Stage files | `git add <file-name>` |
| Save changes locally | `git commit -m "message"` |
| Share changes with the team | `git push` |

### First time only

```bash
git config --global user.name "Your Name"
git config --global user.email "you@example.com"
git clone https://github.com/ORGANIZATION/REPOSITORY.git
cd REPOSITORY
```

This tells Git who you are and copies the project to your computer. Replace `ORGANIZATION` and `REPOSITORY` with the real names.

### Step 1: Retrieve the latest updates

```bash
git checkout develop
git pull --rebase
```

`git pull --rebase` downloads your teammates' commits and replays your unshared commits on top of them. This keeps the history in a straight line, without the extra "merge commit" a plain `git pull` can create. Commit or stash your edits first.

### Step 2: Create a branch for your task

```bash
git checkout -b feature/login-page
```

This creates a branch and moves you onto it. Run `git branch` to see which branch you are on.

### Step 3: Stage your changes

```bash
git status
git add LoginPage.java
git diff --staged
```

- `git status` shows what has changed.
- `git add <file-name>` stages one file. `git add .` stages all changes in the current folder and below.
- `git diff --staged` shows exactly what will be committed.

### Step 4: Commit (save locally)

```bash
git commit -m "Add login page form"
```

This saves the staged changes on your computer. Unstaged changes are not included. Write a short instruction as the message, such as "Fix login timeout bug".

### Step 5: Push (share with the team)

```bash
git pull --rebase origin develop
git push -u origin feature/login-page
```

The first command catches up with `develop`. The second uploads your commits to GitHub. For later updates on the same branch, use:

```bash
git pull --rebase
git push
```

### Step 6: Open a pull request

On GitHub, open a pull request from your branch into `develop`. After a teammate reviews and merges it, delete the branch.

### If something goes wrong

| Problem | What to do |
|---|---|
| Conflict during pull | Fix the marked files, run `git add <file-name>`, then `git rebase --continue` |
| You want to cancel the rebase | `git rebase --abort` |
| Unfinished edits block the pull | `git stash`, pull, then `git stash pop` |
| Push is rejected | `git pull --rebase`, then `git push` |

**Never** force push to `main` or `develop`, or commit passwords or keys.

**Need further assistance?** 
Reach out to Elena Rostova or the Configuration Management team in the `#nexus-sdlc-support` Slack channel. Happy coding!


## Branching Strategy

A **branch** is a separate line of work. For our staged release model, the pod will keep exactly **two active (long-lived) branches**:

| Branch | Purpose | What goes in | Rule |
|---|---|---|---|
| `main` | **Stable, production-ready releases** | Tested work from `develop` | Changes arrive only from `develop`, through a reviewed pull request |
| `develop` | **Ongoing feature integration** | Finished features from developers | Changes arrive through reviewed pull requests |

![Branching strategy diagram: a feature merges into develop, then develop merges into main](branching_strategy_diagram.png)

*Figure: the staged release flow ([PDF version](branching_strategy_diagram.pdf)). The dashed line is a temporary feature branch.*

### From feature to release

| Step | Who | What happens |
|---|---|---|
| **1. Start** | Developer | Creates a temporary feature branch from the latest `develop`, such as `feature/login-page` |
| **2. Build** | Developer | Commits work on the feature branch and pushes it to GitHub |
| **3. Review** | Teammate | Reviews the pull request into `develop` |
| **4. Integrate** | Developer | Merges the approved feature into `develop`, then deletes the feature branch |
| **5. Test** | Team | Tests the combined features on `develop` |
| **6. Release** | Release owner | Merges `develop` into `main` through a reviewed pull request |
| **7. Label** | Release owner | Adds a version **tag** to the release, such as `v1.1` |

A feature branch exists only while its task is in progress, so it is not a third permanent branch.

### Team rules

- Do not push directly to `main` or `develop`.
- Keep each feature branch small and focused.
- Do not rewrite shared history, for example by force pushing.

We recommend protecting both branches in GitHub so these rules are enforced. For private repositories, this depends on our GitHub plan.