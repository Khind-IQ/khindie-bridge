# Data job: a Python script

For file processing, scheduled syncs and reports with no screens. The same pattern works for any
scripting language the maker names.

## Layout

- One script named after the job, such as `sales_sync.py`, at the app's root, plus `requirements.txt`
  with pinned versions and `tests/` with 3 to 5 `unittest` checks on made-up files.
- Input and output folders the job uses (`imports/`, `exports/`) are git-ignored.

## Settings and secrets

```python
import os
from dotenv import load_dotenv

load_dotenv()
API_TOKEN = os.environ["ERP_API_TOKEN"]
OUTPUT_DIR = os.environ.get("OUTPUT_DIR", "exports")
```

- Local runs read `.env` (git-ignored) with `python-dotenv`. Every setting is listed in `.env.example`
  with an empty or made-up value.
- On a server or scheduler, the review team sets them as environment variables or pulls them from a vault.

## Data

- Real data comes only through an approved route (company settings). Read only what the job needs,
  with an app-specific, least-privilege account.
- Use parameterised queries: `cur.execute("select * from orders where id = %s", (order_id,))`.
- Never print rows. Log counts, file names and errors instead.
- Write outputs only to approved company locations or the git-ignored `exports/` folder, and delete
  temporary files that hold company data when the job ends.

## Logging

```python
import logging
import sys
import uuid

RUN_ID = uuid.uuid4().hex[:8]
logging.basicConfig(stream=sys.stdout, level=logging.INFO,
                    format="%(asctime)s %(levelname)s sales-sync run=" + RUN_ID + " %(message)s")
log = logging.getLogger("sales-sync")
```

- Log start, finish, counts and errors. Never log secrets or full personal data.
- Exit with a non-zero code on failure so a scheduler can alert.

## Running and handover

- Run it by hand with `python sales_sync.py` (on Windows, `python` or `py`). Don't set up a scheduled
  task on the maker's computer; the review team decides where it runs after the gate.
- `RUNBOOK.md` says how to run it by hand, how long a run takes, what a good run's log looks like, and
  whether it's safe to re-run after a failure half way.
