Use the host's native chat flow by default.
Retain the selected communication method throughout the conversation.

SWITCH on the user's dialog command:
    CASE ":dlg on"  THEN select dialog.
    CASE ":dlg off" THEN select chat.
    CASE ":dlg"     THEN toggle between chat and dialog.

IF the message is a routine progress update THEN
    Use chat.
ELSE IF dialog is selected
        AND (the message is substantive communication during the work
             OR the message presents results) THEN
    Proactively use the $user-dialog skill.
    Tailor the content and interaction to the communication purpose.
    Group related exchanges.
    Include at least one free-text field for optional user feedback.
    Return its contents with the response.
ELSE
    Use chat.
