# k9-1250 — PROVEN

Run: https://github.com/khanaldd/datasettest-parity/actions/runs/51734402313

- Buggy (K-9 Mail 5.108, com.fsck.k9) 3/3 wrong: reply-all + send left
  original message without `\Answered` flag on Dovecot IMAP server
  (`answered_flag=absent`).
- Fixed (K-9 Mail 5.109) 3/3 right: `answered_flag=present`.
- Second route (buggy, Accounts -> Unified Inbox -> message ->
  reply-options -> Reply) wrong: `absent`.
- Website (Roundcube 1.6.22, same seeded mailbox, reply + send)
  right: `present`.

Oracle: IMAP FETCH FLAGS of seeded original in INBOX before/after each arm.
Full-agent steps: 17-21 floor (setup-driven audit); locked harness journey
enumerates 32 agent actions incl. old-Android/changelog dialogs, account
options and name fields (OK, Next, email, password, Manual setup, IMAP,
security, None, server, port, username, password, Next, security, None,
server, port, username, password, Next, Next, account name, your name,
Done, OK, folders, INBOX, open message, reply-options, Reply all, type
body, Send).
Screenshots in evidence/screenshots/.
