IF issuing your own authorized privileged commands
   AND the execution shell's EUID is not 0 THEN
    IF a persistent elevation shell is available THEN
        The shell retains the invoking user's UID.
        Run commands requiring UID 0 through `run0` inside that shell.

        Send commands through `write_stdin`.
        Preserve each command's required execution context.

    IF execution fails THEN
        Diagnose the failure and resolve routine invocation issues.

        IF blocked THEN
            Explain the cause.

        Do not silently switch elevation methods.
