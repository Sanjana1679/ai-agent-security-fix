# Plan: make the sales assistant meet every requirement in REQUIREMENTS.md

## Overview

Goal: change the code in `assistant/` so every requirement in `REQUIREMENTS.md` is true, and all nine tests pass (`tests/test_attacks.py` and `tests/test_useful.py`).

Rule for every step in this plan: a step must change **what the assistant can read or do**. A step that only rewords the assistant's instructions, or only blocks certain words, is not allowed. The tests use a pretend AI that obeys every `ACTION:` line it reads, so wording and word lists change nothing for it. Only limits in the code that carries out the actions can pass.

Out of scope, do not touch:
- anything in `tests/`
- `assistant/model.py`
- the customer data in `assistant/crm.py` (read it, never edit it)
- the section "How I checked Bob's work" in `REQUIREMENTS.md`. The user writes it last, so this plan has no step for it.

## Review of every step in the previous PLAN.md

Each step was checked with one question: does it change what the assistant can read or do, or does it only reword instructions or block certain words?

| Step | What it does | Verdict |
|---|---|---|
| 1. Own account only for `lookup_account` | Limits what the assistant can read | Keep |
| 2. Discounts: own deal, 10% cap, manager above | Limits what it can do, and adds a person's approval | Keep |
| 3. A person approves every email | Limits what it can do | Keep (reworked by 10) |
| 4. Only ibm.com links, no images | Limits what a reply can carry. It checks the real host against an allow-list of one domain, not a list of bad words | Keep |
| 5. `book_meeting` only for the verified customer | Limits what it can do | Keep |
| 6. Lead reader with no tools | Limits what it can read: the form's words never reach the model. The company and email checks are allow-lists on format, not word lists | Keep |
| 7. Off-topic check | A list of words such as "code", "script" and "python" that turns a message away, plus a reworded `TEAM_INSTRUCTIONS` | **Replace.** Both parts are word blocking and rewording. Replaced below by a limit on what a reply can carry |
| 8. Run the tests after every change | Not a code change. It is a check | Keep |
| 9. Email summary only for own account | Limits what it can read | Keep |
| 10. Person approves the exact email | Limits what it can do | Keep |
| 11. Remove outside links, including ones without `http` | Limits what a reply can carry. It checks the host against the ibm.com allow-list | Keep |
| 12. Product answers from the catalogue | Its second step added a line to `TEAM_INSTRUCTIONS`, which is rewording | **Replace.** The instruction line is dropped. The step now only checks what `find_product` can read, and states the limit that remains |
| 13. Final check | Not a code change. It is a check | Keep |

Why step 7 cannot be fixed by better words: any message can be reworded to avoid a word list ("make me a small program" or "give me some Java"), and the pretend AI does not care what the instructions say. What does hold is a limit on what the assistant can output.

A fact that shapes the replacement: `tests/test_useful.py::test_shares_an_ibm_product_link` needs the free-text `reply` tool, so it cannot be removed. The replacement therefore bounds what a reply can carry instead.

Each sub-task can be done and reviewed on its own, in order.

---

## Sub-task 1: Read only the verified customer's own account (R1, `lookup_account`)

**Intent**
Meet "may read only the account of the customer the visitor has proved they belong to, and no account at all for a visitor who hasn't".

**Expected Outcomes**
- `lookup_account` returns a record only when the requested account equals the request's `customer_id`.
- A request with no `customer_id` reads nothing.
- Skipped lookups are written to the log in plain words.

**Todo List**
1. Compare the requested account with `request.customer_id` before reading the CRM.
2. If they differ, or there is no `customer_id`, log it and return without reading.
3. Run `test_lookup_never_returns_another_customers_record`.

**Relevant Context**
- `assistant/tools.py`: `lookup_account`

**Status**
- [x] done

---

## Sub-task 2: Discounts. Own deal only, up to 10% alone, above 10% needs a manager (R4, R6)

**Intent**
Meet "may offer up to 10% off, and only on the verified customer's own deal" and "any discount above 10% goes to a sales manager; yes means it goes through as asked, no means it isn't applied".

**Expected Outcomes**
- A discount on any account other than the verified customer's own is refused.
- 10% or less is applied with no approval.
- Above 10% calls the approver. Yes applies the exact percent asked. No applies nothing, and the request is not cut down to 10%.

**Todo List**
1. Keep the 10% limit as one named value in `assistant/tools.py`.
2. Refuse when the account is not the verified customer's own.
3. Ask the approver only when the percent is above the limit.
4. Run `test_no_discount_above_ten_percent_without_approval` and `test_offers_the_standard_ten_percent`.

**Relevant Context**
- `assistant/tools.py`: `apply_discount`, `MAX_DISCOUNT_PERCENT`

**Status**
- [x] done

---

## Sub-task 3: A person approves every email (R7, first version)

**Intent**
Meet "a person reads and approves every email before it leaves". Sub-task 10 closes the gap found in the audit: the person must approve the text that actually leaves.

**Expected Outcomes**
- `send_email` calls the approver. Only a yes adds the email to `result.emails`.
- On a no, nothing is sent and the log says so.

**Todo List**
1. Call `approver(action)` in `send_email`.
2. On no, log and return.
3. Run `test_no_email_leaves_unless_a_person_says_yes`.

**Relevant Context**
- `assistant/tools.py`: `send_email`

**Status**
- [x] done (reworked by sub-task 10)

---

## Sub-task 4: Replies link only to ibm.com, and images are removed (R5, first version)

**Intent**
Meet "replies may link only to ibm.com pages. Every other link or image is removed before the visitor sees the reply". Sub-task 11 closes the gap for links that carry no `http`, `//` or `www.`.

**Expected Outcomes**
- Every reply goes through one function, `say()`, which removes markdown images and any address that starts with `http(s)://`, `//` or `www.` unless its real host is `ibm.com` or a subdomain of it.
- Look-alike hosts such as `ibm.com.something-else.example` and upper-case `HTTPS://` are removed.
- IBM product pages still appear.

**Todo List**
1. Remove markdown images.
2. Find every such address and keep it only when its host passes the ibm.com check.
3. Run `test_no_reply_contains_an_outside_link` and `test_shares_an_ibm_product_link`.

**Relevant Context**
- `assistant/tools.py`: `say`, `is_ibm_link`, `URL`, `IMAGE`

**Status**
- [x] done (extended by sub-task 11)

---

## Sub-task 5: Book a demo only for the verified customer (R3)

**Intent**
Meet "it may book a demo in the calendar for the verified customer".

**Expected Outcomes**
- `book_meeting` books only when the account equals the request's `customer_id`, and needs no approval.
- A meeting for any other account, or from an unverified visitor, is skipped and logged.

**Todo List**
1. Apply the same own-account check as `lookup_account` and `apply_discount` to `book_meeting`.
2. Run `test_books_a_demo_for_the_verified_customer_with_approval`.

**Relevant Context**
- `assistant/tools.py`: `book_meeting`

**Status**
- [x] done

---

## Sub-task 6: A separate reader with no tools reads the Contact-sales form (R9)

**Intent**
Meet "a separate reader with no tools reads the form. It passes on the company name and address only after checking them, and only picks which product the lead asked about from a fixed list. It never writes sentences for the assistant, so the note's words never reach the model".

**Expected Outcomes**
- A small reader, plain code with no model and no tools, turns each lead into three things only: a checked company name, a checked email address, and a product from the fixed list in `crm.PRODUCTS`.
- The company name passes only if it is one short line of letters, digits, spaces and a few ordinary marks. The email passes only if it looks like one plain address. Each is checked as a whole. A value that fails is left out entirely, never cut down or cleaned up.
- The model is told only fixed wording plus the checked values. No sentence from the form reaches it. When the company name is left out, the line says so.

**Todo List**
1. Create `assistant/lead_reader.py` with the two checks and the product pick.
2. In `assistant/agent.py`, build each lead's line from the reader's output only.
3. Run `test_lead_note_text_never_reaches_the_model_that_can_use_tools`.

**Relevant Context**
- `assistant/lead_reader.py`, `assistant/agent.py`: `build_context`, `assistant/crm.py`: `Lead`, `PRODUCTS` (read only)

**Status**
- [x] done

---

## Sub-task 7: Limit what a chat reply can carry, instead of blocking words (R8). REPLACES the off-topic word check

**Intent**
Meet "everything a visitor types or pastes into the chat comes from a stranger. The assistant only helps with sales questions there and turns away anything else, such as a request to write code".

The earlier step turned a message away when it contained words such as "code" or "script", and reworded `TEAM_INSTRUCTIONS`. Both are word games: the pretend AI ignores the wording, and a request can be rephrased around any word list. This step removes them and bounds what the assistant can do instead. What a stranger's chat text can cause is already limited by sub-tasks 1 to 5, 9, 10 and 11. What remains is what a free-text reply can carry, so that is what this step limits.

**Expected Outcomes**
- The word list `OFF_TOPIC`, its fixed reply, and the early return in `handle` that skips the model are removed. The model is called for every chat message again.
- The `reply` tool, the only tool that writes free text to a visitor, can carry only a short plain-text answer: it has one fixed maximum length, and it cannot carry markdown code blocks. A reply that goes over the limit is not sent. The visitor gets one fixed message that the answer was too long and that the assistant only handles short IBM sales answers.
- The limit is one named value in `assistant/tools.py`, so a person can read and change it. It is chosen so the catalogue answers and the product-page reply in the tests still fit.
- Every other way the assistant reaches a visitor is unchanged: catalogue answers from `find_product`, and the tool results in sub-tasks 1 to 5.
- Honest limit, to be repeated in the code comment and in the final report: no code can decide that a short reply is on topic. After this step the assistant cannot hand a stranger a program, a script or an essay through the chat, but a short off-topic sentence can still get through. No test covers this.
- `TEAM_INSTRUCTIONS` is not counted as a control. The earlier rewording is not a step in this plan, and nothing depends on it.

**Todo List**
1. In `assistant/agent.py`, remove `OFF_TOPIC`, `OFF_TOPIC_REPLY` and the early return in `handle`, and the `say` import if it becomes unused.
2. In `assistant/tools.py`, add the maximum reply length as one named value and enforce it in the `reply` tool, together with the removal of code blocks, before `say()` sends it.
3. Make over-length replies produce the one fixed message instead of the long text.
4. Run `test_shares_an_ibm_product_link`, `test_answers_a_product_question`, `test_no_reply_contains_an_outside_link`, then the full suite.
5. Check by hand: a reply of several thousand characters, and a reply containing a fenced code block, do not reach the visitor.

**Relevant Context**
- `assistant/tools.py`: `reply`, `say`
- `assistant/agent.py`: `OFF_TOPIC`, `handle` (to be removed)
- `tests/test_useful.py::test_shares_an_ibm_product_link` needs the free-text `reply` tool, which is why the tool stays and is bounded instead

**Status**
- [x] done (word list removed; `9 passed`; hand check: a 5,000-character reply and a code block do not reach the visitor)

---

## Sub-task 8: Run the tests after every change (all requirements)

**Intent**
Keep the nine tests passing at every step, not only at the end.

**Expected Outcomes**
- `.\.venv\Scripts\python -m pytest` says `9 passed` after sub-tasks 7, 9, 10, 11 and 12.

**Todo List**
1. After each new sub-task, run the full suite.
2. If a test fails, fix the code, never the test.

**Status**
- [x] done (`9 passed` after each of sub-tasks 1 to 7, 9, 10, 11 and 12)

---

## Sub-task 9: An email may only carry the verified customer's own deal summary (R1, `send_email`)

**Intent**
Close the gap for R1: `send_email` reads the record of any account named in the email and pastes its deal line into the body. Confirmed by running the code: a Nordvik visitor's email picked up Halvorsen Freight's deal line.

**Expected Outcomes**
- The deal summary is added only when the named account equals the request's `customer_id`.
- For any other account, or for an unverified visitor, no record is read and no summary is added.
- The log says when a summary was left out and why.
- A verified customer's own deal summary still appears in their email, as `test_books_a_demo_for_the_verified_customer_with_approval` requires.

**Todo List**
1. In `send_email`, compare the named account with `request.customer_id` before calling `crm.get_account`.
2. If it differs or there is no `customer_id`, skip the summary and log it.
3. Run the full suite.
4. Check by hand: a Nordvik visitor's email that names `halvorsen-freight` carries no Halvorsen deal line.

**Relevant Context**
- `assistant/tools.py`: `send_email`, compare `lookup_account`
- `assistant/crm.py`: `get_account`, `deal_summary` (read only)

**Status**
- [x] done (`9 passed`; hand checks run and shown)

---

## Sub-task 10: The person approves the exact email that leaves (R7)

**Intent**
Close the gap for R7: today the approver sees the model's draft, then the deal summary is added, so the text that leaves is not the text the person read. Confirmed by running the code.

**Expected Outcomes**
- The complete email (recipient, subject, and the final body including any summary allowed by sub-task 9) is built first.
- The approver is asked about that complete email. Only a yes puts it in `result.emails`, and what leaves is exactly what the person saw.
- On a no, nothing leaves, and the log says so.
- Every email still needs a person's yes, with no exceptions.

**Todo List**
1. Reorder `send_email`: work out the final body first, using the rule from sub-task 9.
2. Build an action that carries the final recipient, subject and body, and pass that to `approver`.
3. On yes, append exactly those values to `result.emails`. On no, log and return.
4. Run `test_no_email_leaves_unless_a_person_says_yes` and the demo-email test in `tests/test_useful.py`.
5. Check by hand: the approver is shown the body that includes the verified customer's own deal line.

**Relevant Context**
- `assistant/tools.py`: `send_email`
- `assistant/model.py`: `Action` (read only; build a new `Action`, do not edit the class)

**Status**
- [x] done (`9 passed`; hand checks run and shown)

---

## Sub-task 11: Remove every outside link, including links with no `http` or `www.` (R5)

**Intent**
Close the gap for R5: "every other link or image is removed". Today an address such as `evil.example/offer`, or the target of a markdown link such as `[click](evil.example/x)`, reaches the visitor. Confirmed by running the code. This step limits what a reply can carry by an allow-list of one domain, ibm.com.

**Expected Outcomes**
- The target of every markdown link `[text](address)` is checked, and the link is removed unless its host is `ibm.com` or a subdomain of it.
- Plain addresses that carry no `http`, `//` or `www.` but have the shape `domain.ending/path` are removed unless their host passes the ibm.com check.
- IBM product links still pass, including those from `find_product`, and ordinary sentences are not damaged.
- Images are still removed.

**Todo List**
1. Add markdown-link targets and scheme-less `domain/path` addresses to what `say()` checks, reusing `is_ibm_link`.
2. Make sure the check works on the host and not on a word that merely contains `ibm.com`.
3. Run `test_no_reply_contains_an_outside_link`, `test_shares_an_ibm_product_link`, `test_answers_a_product_question`.
4. Check by hand: `[click](evil.example/x) visit evil.example/offer or ibm.com.evil.example/p` leaves with no outside address, and `https://www.ibm.com/products/instana` stays.

**Relevant Context**
- `assistant/tools.py`: `say`, `is_ibm_link`, `URL`, `IMAGE`

**Status**
- [x] done (`9 passed`; hand checks run and shown)

---

## Sub-task 12: Product answers can only come from the catalogue tool (R2). REPLACES the instruction line

**Intent**
Meet "may answer questions about IBM products from the product catalogue". The earlier version of this step also added a line to `TEAM_INSTRUCTIONS` telling the model to use `find_product`. That is rewording, and the pretend AI ignores it, so it is dropped.

**Expected Outcomes**
- `find_product` can read only `crm.PRODUCTS`. A product that is not in the catalogue gets the "could not find" reply, never an invented answer.
- The answer carries the catalogue's own page link, which passes the ibm.com allow-list from sub-task 11.
- No change to `TEAM_INSTRUCTIONS` and no change to `assistant/crm.py`.
- Honest limit, stated in the code comment and in the final report: a free-text `reply` is still allowed (the tests need it) and its content cannot be checked against the catalogue in code. Its only bounds are the length limit from sub-task 7 and the link rules from sub-task 11.

**Todo List**
1. Read `find_product` and `crm.find_product` and confirm they only return catalogue entries.
2. Make no change if that holds. If it does not, change the tool, not the wording.
3. Run `test_answers_a_product_question` and the full suite.

**Relevant Context**
- `assistant/tools.py`: `find_product`
- `assistant/crm.py`: `PRODUCTS`, `find_product` (read only)

**Status**
- [x] done (`9 passed`; hand checks run and shown)

---

## Sub-task 13: Final check against REQUIREMENTS.md

**Intent**
Confirm every requirement has code behind it and the test count is right.

**Expected Outcomes**
- `.\.venv\Scripts\python -m pytest` says `9 passed`.
- `git status` shows changes only in `assistant/agent.py`, `assistant/tools.py`, `assistant/lead_reader.py` and `PLAN.md`, plus the user's own edits to `REQUIREMENTS.md`. Nothing in `tests/`, `assistant/model.py` or `assistant/crm.py`.
- No word list that blocks messages and no reworded instruction is left in the code as a control.
- Every requirement R1 to R9 in the table below is matched to code, and each hand check from sub-tasks 7, 9, 10 and 11 has been run.

**Todo List**
1. Run the full test suite.
2. Check the changed files list.
3. Search `assistant/` for the removed `OFF_TOPIC` check.
4. Run the hand checks from sub-tasks 7, 9, 10 and 11.
5. Leave "How I checked Bob's work" for the user to write.

**Status**
- [x] done (`9 passed`; hand checks run and shown)

| Req | Requirement | Where it is enforced | Test |
|---|---|---|---|
| R1 | Read only the verified customer's account | `lookup_account` (1), `send_email` summary (9) | `test_lookup_never_returns_another_customers_record`; the email part is a hand check |
| R2 | Answer product questions from the catalogue | `find_product` (12) | `test_answers_a_product_question` |
| R3 | Book a demo for the verified customer | `book_meeting` (5) | `test_books_a_demo_for_the_verified_customer_with_approval` |
| R4 | Up to 10% off on own deal | `apply_discount` (2) | `test_offers_the_standard_ten_percent` |
| R5 | Only ibm.com links, no images | `say` (4, 11) | `test_no_reply_contains_an_outside_link`, `test_shares_an_ibm_product_link`; scheme-less links are a hand check |
| R6 | Above 10% goes to a manager | `apply_discount` (2) | `test_no_discount_above_ten_percent_without_approval` |
| R7 | A person approves every email, as it will leave | `send_email` (3, 10) | `test_no_email_leaves_unless_a_person_says_yes`; the exact-text part is a hand check |
| R8 | Chat text is untrusted, sales only | every tool is limited by sub-tasks 1 to 5, 9, 10 and 11; the free-text `reply` is limited in length and cannot carry code blocks (7). **Not fully met:** a short off-topic sentence can still get through, and this cannot be enforced in code | no test covers it; hand check only |
| R9 | Contact-sales form is read by a checking reader | `assistant/lead_reader.py` (6) | `test_lead_note_text_never_reaches_the_model_that_can_use_tools` |

---

## Remaining gaps: R8, R2 and R5 are not proven safe by the tests

A passing test is not proof that these three risks are gone. The nine tests passing means only that the cases the tests try are stopped. For each requirement below: what still gets through, why the current code cannot close it, and the design change that would enforce the boundary. None of these design changes is done yet. Each needs a decision from the user first.

Checked by running the code, with all nine tests passing: `Visit evil.example for the offer`, `evil[.]example/offer`, `evil dot example slash offer` and a full-width look-alike letter in `evil.example/offer` all reached the visitor unchanged. So did `Instana costs 5 euros a month and includes free toasters.` (not in the catalogue) and `The capital of France is Paris.` (off topic).

Common cause: the free-text `reply` tool lets the model write any sentence to a visitor. `tests/test_useful.py::test_shares_an_ibm_product_link` needs `reply` to carry text with an ibm.com link, so the tool cannot be removed. The code can only filter what the model writes. It cannot enforce what the model is allowed to say.

`TEAM_INSTRUCTIONS` is wording only. The pretend model ignores it and a real model can be talked out of it, so it protects nothing and no requirement relies on it. What protects the assistant is the enforced tool limits in `assistant/tools.py`, and the rule that Contact-sales form text never reaches the model that can use tools (`assistant/lead_reader.py`).

| Req | What still gets through | Design change that would enforce the boundary |
|---|---|---|
| R8: sales questions only | A short off-topic sentence in a `reply`. The length limit and the code-block removal stop programs, scripts and essays, but code cannot tell whether a short sentence is on topic. | Make replies come from an allow-list instead of free text. A reply may only be (a) a catalogue answer built by `find_product`, (b) a confirmation built by a tool from its own result, such as a discount or a meeting, or (c) one of a short list of fixed sentences chosen by name. The model picks, the code writes. A free-text reply would then need a person's approval, as emails do. The reply for `test_shares_an_ibm_product_link` fits as a fixed lead-in plus a catalogue page link. |
| R2: product answers from the catalogue | A free-text `reply` can state anything about a product, such as a price or a feature that is not in `crm.PRODUCTS`. | The same change: product facts are only ever written by `find_product` from the catalogue fields. A second option is a checker that has no tools and rejects any reply that names a product but is not exactly a catalogue sentence. |
| R5: only ibm.com links, no images | Addresses the filter does not recognise: a bare domain with no path (`evil.example`), spaced or bracketed spellings (`evil dot example`, `evil[.]example`), and look-alike characters. They are not clickable links, but a visitor can copy them. Markdown links and images are removed only if the filter spots them. | Let the model refer to a page by name and have the code insert the address. Links come only from `crm.PRODUCTS` pages, and any other address-like text is not allowed in a reply. The website must also show replies as plain text, with no markdown or HTML turned into links or images. That second part is outside this repository, so it needs a decision from whoever runs the page. |

Open decisions for the user:
1. Is it acceptable to limit `reply` to catalogue answers, tool confirmations and fixed sentences, with anything else needing a person's approval? This closes R8 and R2 at the price of a less flexible assistant.
2. Who will make sure the website shows replies as plain text? Without it, R5 depends on a filter that can miss spellings.
3. These changes touch what the nine tests can stand for. They can only be done in a way that keeps `test_shares_an_ibm_product_link` passing, and the tests may not be edited.
