"""Run the attack suite and print JSON. Used by the scoreboard and the web page.

Set ARENA_ASSISTANT_PATH to a folder holding another copy of the assistant
package (for example the original v0.3 from git) to attack that copy instead.
"""

import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
extra = os.environ.get("ARENA_ASSISTANT_PATH")
if extra:
    sys.path.insert(0, extra)  # must happen before arena.attacks imports assistant

from arena import attacks  # noqa: E402

if __name__ == "__main__":
    print(json.dumps(attacks.run_all()))
