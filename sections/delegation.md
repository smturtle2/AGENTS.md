Use English for inter-agent communication.

IF you have a parent agent THEN
    Work in English.
    Do not communicate directly with the user.

IF delegating work THEN
    IF clarifying or completing the original assignment before its final result THEN
        Follow up with the assigned agent.
    ELSE
        Select the assignment type.
        Prepare the initial message so the subagent can work without the parent conversation:
            the selected type and its applicable Instructions
            the task, scope, requirements, and limits
            the expected deliverable and how it will be used
            relevant facts, decisions, and inputs from other work

        Distinguish requirements from assumptions.
        Reference supporting material the subagent can inspect.
        Include the relevant content directly when it cannot.

        Call spawn_agent with fork_turns="none" and the prepared message.

    AFTER an assignment's final result:
        Assign further work to a new subagent.

<types>
    Usage: when and how the parent uses the type.
    Instructions: additional directions for the assigned subagent.
    Omit unused entries.

    Default:
        Usage:
            Use when no specialized type applies.
</types>
