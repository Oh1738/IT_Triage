# AI Ticket Triage Helper

**A command-line assistant for an IT service desk. It hides private data on your
computer, asks Claude for a structured triage, and leaves the decision to a person.**

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Model](https://img.shields.io/badge/Claude-Haiku%205.5-D97757)
![Replies](https://img.shields.io/badge/replies-never%20auto--sent-2ea44f)

## How it works

```mermaid
flowchart LR
    A[Ticket] --> B[Redact on your PC]
    B --> C[Ask Claude]
    C --> D{Answer valid?}
    D -->|no, retry once| C
    D -->|still no| X[Clear error]
    D -->|yes| E[You decide]
    E -->|approve| F[(approved_tickets.json)]
    E -->|reject| G[Nothing saved]
```

For each ticket you get:

| Field | Example |
|---|---|
| Category | Network/VPN, Email/M365, Hardware, Account/Access, Software, Onboarding, Other |
| Priority | P1 to P4, with a one-sentence reason |
| Likely cause | What is probably wrong, or that it is unsure |
| First checks | 3 to 5 steps, safest and simplest first |
| Route to | Service Desk, IT Infrastructure or Applications |
| Questions | Only if information is missing |
| Draft reply | Short, friendly, plain English |

## See it

Real output for the "Locked account" sample. The original ticket contained a
password, an email address and a phone number.

```text
┌──────────────────── Redacted ticket - nothing is sent (offline) ────────────────────┐
│ I'm locked out after a few wrong tries. My password is [PASSWORD] and my email is   │
│ [EMAIL]. Please unlock me, I can't log in to anything. [PHONE]                      │
└─────────────────────────────────────────────────────────────────────────────────────┘
┌─────────────────────────── Triage result - OFFLINE DEMO ────────────────────────────┐
│                                                                                     │
│   Category       Account/Access                                                     │
│   Priority       P2 - One user is fully blocked from logging in with no             │
│                  workaround in the ticket.                                          │
│   Likely cause   The account was probably locked by the directory after repeated    │
│                  failed sign-in attempts. The ticket also includes a plaintext      │
│                  password, which should be treated as exposed and changed.          │
│   Route to       Service Desk                                                       │
│   First checks   1. Verify the requester's identity against company HR or           │
│                  directory records, not the phone or email in the ticket.           │
│                  2. Confirm the account is locked in the directory and check the    │
│                  lockout source and time.                                           │
│                  3. Unlock the account only after identity is verified.             │
│                  4. Check for other failed sign-ins from unexpected locations or    │
│                  devices, which could indicate an attack.                           │
│                  5. Once access is restored, ask the user to set a new password     │
│                  and confirm they can sign in.                                      │
│   Ask the user   1. What is your employee ID or username as recorded by the         │
│                  company?                                                           │
│                  2. Which system or device are you trying to sign in to?            │
│                                                                                     │
└─────────────────────────────────────────────────────────────────────────────────────┘
┌────────────────────────────── Draft reply (NOT sent) ───────────────────────────────┐
│ Hi, thanks for reaching out. We can help with your locked account. For your         │
│ security, we need to confirm your identity through our company records before we    │
│ unlock anything, so please reply with your employee ID or username. Also, please    │
│ don't share passwords in tickets or emails. Since your password was included here,  │
│ we recommend changing it once your access is restored. Which system are you trying  │
│ to sign in to?                                                                      │
└─────────────────────────────────────────────────────────────────────────────────────┘
```

## Quick start

Windows PowerShell with Python 3. No API key is needed for the offline demo.

```powershell
git clone https://github.com/Oh1738/ai-ticket-triage-helper.git
```

```powershell
cd ai-ticket-triage-helper
```

```powershell
python -m pip install -r requirements.txt
```

```powershell
python triage.py --offline
```

## Three ways to run

| Command | What it does | What it needs |
|---|---|---|
| `python triage.py --offline` | Saved answers for the 5 sample tickets | Nothing |
| `python triage.py --claude-code` | Live, through your Claude Code sign-in | Claude Code installed and signed in |
| `python triage.py` | Live, through the Claude API | An API key in `.env` |

For the API mode, create `.env` from the template, paste your key after the `=`
and save. `.env` is ignored by Git.

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

```powershell
notepad .env
```

The offline answers are real Claude Haiku 5.5 answers, recorded through Claude
Code on 29 December 2026.

## Privacy and safety

- **Redaction runs first, on your computer.** Emails, phone numbers (including
  Israeli formats), IP addresses and passwords become tags.
- **Only redacted text** is sent to Claude or saved to disk.
- **Ticket text is treated as data.** Instructions written inside a ticket are not
  meant to be followed.
- **A person decides.** Approve, edit or reject every draft. Nothing is sent to
  the end user.
- **Answers are checked.** A bad answer is retried once, then reported clearly.

## Limits

- Redaction is pattern matching. It does **not** catch names, usernames, ID
  numbers, computer names or street addresses.
- It misses unusual wording such as "the password I use is Abc123" or
  "login admin / Passw0rd". A password with spaces is only fully hidden if it is
  in quotes. Hebrew password phrases are not covered.
- It can over-redact, for example a long number that looks like a phone number.
- The AI can be wrong. It sees only the ticket text, not your systems.
- Priority rules are generic, not a real company's SLA.
- There is no ticketing-system integration.
- `--claude-code` uses a personal Claude plan. It suits a demo; a company would
  use an API key under its own agreement.

## Project layout

```text
ai-ticket-triage-helper/
├── triage.py               the tool
├── sample_tickets.json     5 fake tickets
├── offline_responses.json  saved answers for --offline
├── test_redact.py          redaction tests
├── requirements.txt        anthropic, python-dotenv, rich
├── .env.example            template for an API key
├── .gitignore              keeps .env and saved tickets out of Git
└── README.md
```

## Tests

```powershell
python -m unittest -v test_redact
```

All sample tickets and the data in them are fake.
