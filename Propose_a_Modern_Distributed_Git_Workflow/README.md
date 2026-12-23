# Migrating to a Distributed Git Workflow

A scenario-based Configuration Management task: a proposal for moving a development pod at NexusFlow AI from a legacy centralized version control system to **Git** and **GitHub**. It is written for readers with no previous Git experience.

## Deliverables

| File | Description |
|---|---|
| [`migration_proposal.md`](migration_proposal.md) | The migration proposal |
| [`branching_strategy_diagram.png`](branching_strategy_diagram.png) | Branching strategy diagram (image) |
| [`branching_strategy_diagram.pdf`](branching_strategy_diagram.pdf) | Branching strategy diagram (PDF) |

## What the Proposal Covers

- Centralized and distributed version control compared
- The difference between Git and GitHub
- The Git file lifecycle: working copy, staging area and commit
- A daily command cheat sheet, including `git pull --rebase`, `git commit` and `git push`
- A branching strategy for staged releases

## Branching Strategy

| Branch | Purpose |
|---|---|
| `main` | Stable, production-ready releases |
| `develop` | Ongoing feature integration |

Features are built on temporary branches, merged into `develop` through pull requests, and released by merging `develop` into `main`.

![Branching strategy diagram](branching_strategy_diagram.png)

## Tools Used

Git, GitHub, Markdown, a diagramming tool and the command line.

## Author

**Mohamed Salah**
