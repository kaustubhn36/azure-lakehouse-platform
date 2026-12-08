# Module 2 break-fix: reading a secret from Key Vault

`read_secret_broken.py` signs in **as you** (a browser window opens) and reads the secret `demo-api-key` from your Key Vault.

It has three bugs:

| # | Kind |
|---|---|
| 1 | Fails: the request never reaches your vault |
| 2 | Fails: the vault rejects the request |
| 3 | Runs, but does something you must never do with a secret |

How to work:

1. Follow the setup at the top of the file (two `pip install` packages, two environment variables).
2. Run it, read the error, fix one bug at a time, run again.
3. Compare with the answer key in [Lab Part 8](../../docs/02-lab-identity-and-secrets.md#part-8-break-fix-read-the-secret-from-your-laptop).

Don't change this file in the repository: it stays broken for the next learner. Copy it, fix your copy.
