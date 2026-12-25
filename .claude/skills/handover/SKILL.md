---
name: handover
description: End-of-session handover for GrantEd — update docs/progress.md with what was built, its honest status, what I learned, open questions, debt and the next task. Use at the end of every working session.
---

# /handover — end the session properly

1. Look at what changed this session: `git status`, `git diff`, and `git log` since the last handover entry in `docs/progress.md`.
2. Update `docs/progress.md`:
   - Tick completed tasks in **Current week**, and add new ones that came up.
   - Add an entry under **Session log** (newest first) covering:
     - **Built:** files and features, each with an honest status: designed / implemented / tested / verified with official data / deployed
     - **Learned:** 2–4 concepts I should now be able to explain
     - **Open questions:** research or technical questions that are still unresolved
     - **Next task:** the single most useful thing to do next session
   - Add any bug to **Known bugs** and any shortcut to **Technical debt**.
   - Record any new architectural decision under **Decisions needing an ADR**.
3. Check every line you write against the repository, not memory: `git log`, merged PRs, test and validator output, and GitHub settings or issues. Fix any older line that's no longer true.
4. Check the README status table still matches reality. Correct it if not.
5. Commit `docs/progress.md` without asking me, following "Keeping `docs/progress.md` current" in CLAUDE.md. Tell me in one or two lines what changed.
6. End with one practice question on the most important thing from this session. It's optional for me, so never wait for the answer.
