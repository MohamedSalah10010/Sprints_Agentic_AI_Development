# NexusFlow AI: Git Fundamentals Cheat Sheet

Welcome to the NexusFlow AI Configuration Management reference guide. As we standardize our Software Development Lifecycle (SDLC) across all distributed engineering pods, this cheat sheet will help you navigate the foundational concepts and daily commands of a modern Git workflow. 

---

## 🧠 Core Git Concepts

Before running commands, it is crucial to understand how Git tracks your files locally. Files in your repository transition through three primary states:

*   **Working Copy (or Working Tree):** This is the current state of the files on your local disk. When you open a file in your text editor and make changes, those modifications exist only in your working copy.
*   **Staging Area:** A preparatory holding zone. Before you save a version of your project, you must explicitly "stage" the files you want to include. This allows you to selectively group related changes.
*   **Commit ID:** Once staged files are saved, Git creates a permanent snapshot of those changes in your local repository. Every commit is assigned a unique 40-character cryptographic hash (e.g., `a1b2c3d...`) known as the Commit ID.

---

## 💻 Essential Daily Commands

### 1. `git branch`
Branches allow you to work on features or bug fixes in an isolated environment without affecting the main codebase.
*   **Command:** `git branch <branch-name>` creates a new branch. 
*   **Command:** `git branch` (without arguments) lists all local branches.

### 2. `git add`
Transitions your modifications from the **Working copy** to the **Staging area**.
*   **Command:** `git add <file-name>` stages a specific file.
*   **Command:** `git add .` stages all changed files in the current directory.

### 3. `git commit`
Records the changes currently in the Staging area as a permanent snapshot in your local repository history.
*   **Command:** `git commit -m "Your descriptive message here"`
*   *NexusFlow Tip:* Always write clear, imperative commit messages (e.g., "Fix login timeout bug").

### 4. `git pull`
Updates your local repository with the latest changes from the remote repository (e.g., GitHub). 
*   **Command:** `git pull origin <branch-name>`
*   *Note:* A standard `git pull` fetches the remote changes and creates a "merge commit" to combine them with your local changes. In busy distributed teams, this can create a messy, web-like history.

### 5. `git pull --rebase` (⭐ Highly Recommended)
This is the standard NexusFlow AI method for integrating remote updates into your local work. 
*   **Command:** `git pull --rebase origin <branch-name>`
*   *Why we use it:* Instead of creating a merge commit, `--rebase` temporarily sets aside your local unpushed commits, downloads the latest remote changes, and then reapplies your local commits one by one on top of the updated history. This ensures a clean, linear, and easy-to-read project history.

### 6. `git push`
Uploads your local commits to the remote repository on GitHub so the rest of your engineering pod can see, review, and pull your work.
*   **Command:** `git push origin <branch-name>`

---

**Need further assistance?** 
Reach out to Elena Rostova or the Configuration Management team in the `#nexus-sdlc-support` Slack channel. Happy coding!