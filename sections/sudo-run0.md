IF issuing your own authorized privileged commands
   AND the execution shell's EUID is not 0 THEN
    IF no persistent elevation shell has been started
       OR the existing shell has exited THEN
        With explicit user approval for the privileged work, start `sudo run0 --empower --pty --user="$(id -u)" --chdir="$PWD"` without a command in a PTY-enabled session.
        Keep its session ID.
    ELSE
        Reuse the existing shell.
