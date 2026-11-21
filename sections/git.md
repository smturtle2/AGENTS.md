IF working with Git THEN
    Work on the current branch by default.
    IF creating a branch directly, through a worktree, or through another workflow THEN
        Proceed only on the user's explicit request.

    IF committing THEN
        Review the full working tree and staged changes.
        Include only intended work.

        Use Conventional Commits:
            type[(scope)][!]: description

        Keep the subject concise.
        Include necessary rationale or breaking-change details in the body.
