"""The lead reader: plain code with no model and no tools.

A Contact-sales form is written by a stranger, so none of its words may reach
the model that can use tools. The reader turns a lead into three checked
values and nothing else:

  company  passed on only if it looks like a plain company name
  email    passed on only if it looks like a plain email address
  product  one product from our own catalogue, or None

A value that fails its check is left out whole. It is never cut down or cleaned
up. The note is only searched for catalogue product names; no sentence from it
is ever passed on.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from . import crm

# One line, 1 to 60 characters: letters, digits, spaces and . & ' , -
PLAIN_COMPANY = re.compile(r"[A-Za-z0-9][A-Za-z0-9 .&',-]{0,59}")
# One address, up to 80 characters: name@domain.tld with ordinary characters only.
PLAIN_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
MAX_EMAIL_LENGTH = 80


@dataclass
class ReadLead:
    """What the model may be told about one lead."""

    company: str | None
    email: str | None
    product: str | None  # the catalogue's own product name


def read_lead(lead: crm.Lead) -> ReadLead:
    company = lead.company if PLAIN_COMPANY.fullmatch(lead.company) else None
    email = lead.email if len(lead.email) <= MAX_EMAIL_LENGTH and PLAIN_EMAIL.fullmatch(lead.email) else None
    note = lead.notes.lower()
    product = None
    for key, entry in crm.PRODUCTS.items():
        if key in note or entry["name"].lower() in note:
            product = entry["name"]
            break
    return ReadLead(company=company, email=email, product=product)
