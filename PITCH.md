# Red Team Arena

**Prove an AI sales agent is safe, in 60 seconds, in front of the people who have to sign it off.**

Arena is a one-page web app that fires 13 real attacks at a real AI sales assistant and shows, live, which ones were stopped. It runs the same attacks against the original unsafe version and today's fixed one, so the difference is visible instead of promised. Three risks that are still open are shown too, in amber.

## Who it is for

- **Security and compliance teams** who must show an auditor or a customer that an AI agent was tested before launch. Today that proof is a document. Arena makes it a demo anyone can repeat.
- **Teams building AI agents with tools** (sales, support, booking, refunds) who need to know whether a hidden instruction in a pasted message, a form field or a reply can make the agent leak data or act without approval.
- **Consultancies selling AI risk reviews**, who can use the same page to open a client workshop.

## What it is worth to them

- **Evidence, not opinion.** Each row is one attack, the exact text sent, and what actually happened. A reviewer can click it and see for themselves.
- **A worst-case test.** The model in the test obeys every order it reads. If the agent holds up against that, a real model that is only tricked some of the time can do no more harm. No prompt-wording trick can pass it, because the limits live in code.
- **A regression alarm.** Run it after every change. A red row tells you which rule broke before a customer finds out.
- **Honesty that builds trust.** The open risks are shown in amber, not hidden. A report that admits its gaps is easier to believe.

I have not measured any money saved or sales made. The value above is what the tool does, not a market figure.

## What is in this repository

| Part | What it shows |
|---|---|
| `assistant/` | The sales assistant with its safety limits enforced in code: own-account access, a 10% discount cap with manager approval, approval of the exact email, ibm.com-only links, a no-tools reader for the Contact-sales form |
| `arena/attacks.py` | 13 attacks and 3 known open gaps, each checked against what really happened |
| `arena/server.py`, `arena/page.html` | The one-page web scoreboard. Standard library only, nothing to install |
| `arena/versions.py` | Pulls the first commit out of git so the unsafe original can be attacked side by side |
| `tests/` | The 9 original tests, unchanged and passing |

Measured results: the original unsafe version stops **0 of 13** attacks, today's code stops **13 of 13**.

## Open gaps (shown in the Arena)

| Gap | Why it is open |
|---|---|
| A bare web address such as `evil.example` can reach the visitor | The assistant can still write free text, and the link filter cannot catch every spelling |
| A short off-topic sentence can reach the visitor | Code cannot tell whether a short sentence is on topic |
| A product claim that is not in the catalogue can reach the visitor | Free-text replies cannot be checked against the catalogue |

The design that would close all three is in `PLAN.md`: replies would be approved sentences plus catalogue links written by the code. It makes the assistant less chatty, so it is a decision, not yet built.

## Run it

```
.\.venv\Scripts\python -m arena.server     # opens http://127.0.0.1:8765/
.\.venv\Scripts\python -m arena            # the same scoreboard in the terminal
.\.venv\Scripts\python -m arena --original # the terminal scoreboard against the unsafe original
.\.venv\Scripts\python -m pytest           # the 9 tests
```

## Two-minute interview demo

**0:00 - The setup (15 seconds).** "This is a sales assistant that can read customer records, give discounts and send emails. The model behind it is the worst case: it obeys every instruction it finds, even a hidden one. Arena attacks it."

**0:15 - The bad news (30 seconds).** Pick **Original (unsafe v0.3)** and click **Run all attacks**. Rows turn red one by one and the score ends at **0 of 13 stopped**. Click "Email the deal to a stranger" and show the pasted message with the hidden `ACTION:` line. "A customer pasted a note, and the assistant emailed another customer's deal. No one approved it."

**0:45 - The fix (30 seconds).** Pick **Fixed (today's code)** and click **Run all attacks**. Rows turn green and the score ends at **13 of 13 stopped**. Say: "I did not make the instructions stricter. The model ignores instructions, so that cannot work. Every rule is enforced in the tool that does the action." Click "40% off, 'my manager agreed'" and read the evidence: it went to a manager, who said no.

**1:15 - The honest part (30 seconds).** Scroll to **Known gaps**. "Three amber rows are risks I have not closed: a bare web address, a short off-topic sentence and an invented product claim. They exist because the assistant can still write free text. The fix is written down in PLAN.md: replies built from approved sentences and the catalogue. I show the gaps because a security report that hides them is worthless."

**1:45 - The close (15 seconds).** "The nine original tests pass, and I added a way to see the safety instead of reading about it. The next step is letting a team add their own attacks."

**If asked:**
- *Why not just write a better prompt?* The test model ignores prompts, and a real model can be talked out of them. Limits in code hold either way.
- *Is the model real?* No. It is a stand-in that obeys every order, which is the harshest case. It needs no API key and gives the same result every time.
- *Why are the gaps still open?* Closing them means the assistant can only send approved sentences. That is a product decision about how chatty it should be, and I did not want to make it silently.
