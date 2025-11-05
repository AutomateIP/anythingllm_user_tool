# AnythingLLM User Management

A Python CLI tool for managing users in AnythingLLM.

## Setup

1. Create virtual environment and install dependencies:
```bash
python3 -m venv .venv
source .venv/bin/activate  # On macOS/Linux
pip install -r requirements.txt
```

2. Create `.env` file:
```env
ANYTHINGLLM_BEARER_TOKEN=your-token-here
ANYTHINGLLM_BASE_URL=https://anythingllm.tools-dev.itential.io
```

## Usage

### List Users

```bash
python anythingllm_cli.py --list-users
```

Output:
```
Found 3 user(s):

Username             Role
-----------------------------------
admin                admin
john.polansky        admin
test.user            default
```

### Add Users from CSV

```bash
python anythingllm_cli.py --add-users users.csv
```

CSV format:
```csv
name,email
joksan,joksan.flores@itential.com
john,john.doe@example.com
```

Output:
```
Creating users from users.csv...

Creating user joksan.flores (joksan.flores@itential.com)... ✓ ID: 3

============================================================
Summary:
============================================================
Successfully created: 1
Failed: 0

Users Created:
------------------------------------------------------------
Username             Email                          Role
------------------------------------------------------------
joksan.flores        joksan.flores@itential.com     default

Default password for all users: ke3pauT0m4t1onWe1rd
Users can log in at: https://anythingllm.tools-dev.itential.io
```

**Notes:**
- Usernames are derived from email (part before @)
- Default password: `ke3pauT0m4t1onWe1rd`
- All users created with "default" role
