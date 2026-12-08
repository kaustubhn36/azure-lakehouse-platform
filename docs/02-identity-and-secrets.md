# Module 2: Identity and Secrets

> **Level 1 · Foundations.**
> **Goal:** understand **who** is talking to Azure (users, groups, service principals, managed identities), **how** they prove it (tokens), and **where secrets live** (Key Vault). By hand in the portal you'll switch access to **groups**, create a **Key Vault** with Azure RBAC, discover that being **Owner is not enough** to read a secret, grant access at **vault and single-secret scope**, use **versions** and **soft delete**, and read a secret from your laptop with a short Python program you fix yourself.
> **Time:** theory 1.5 hours · lab 2 hours · **Cost:** a few paise. Key Vault Standard bills per 10,000 operations; this lab performs a few dozen.
> **Hands-on part:** [Module 2 Lab](02-lab-identity-and-secrets.md)
> **Before you start:** [Module 1](01-azure-foundations.md) is done: `rg-lakehouse-dev-cin`, the two policies, `id-lakehouse-pipelines` and the test user `de.reader` exist.

---

## 1. What is it?

Every request to Azure carries an **identity**. Every data platform has **secrets**: database passwords, API keys, connection strings. This module is about getting both right, because almost every real security incident in data engineering is one of them going wrong.

| What you set up | Name | Why |
|---|---|---|
| Security group | `grp-lakehouse-dev-readers` | Access is granted to groups, never to individual people |
| Key vault | `kv-lakehouse-dev-<xx>` | The only place secrets are allowed to live |
| Data role for you | *Key Vault Secrets Officer* on the vault | Manage secrets (control-plane Owner isn't enough) |
| Data role for pipelines | *Key Vault Secrets User* for `id-lakehouse-pipelines` | Read secrets, nothing else; used from Module 7 |
| Single-secret role | *Key Vault Secrets User* for `de.reader` on **one** secret | The narrowest scope Azure offers |
| Metadata role for the group | *Key Vault Reader* for `grp-lakehouse-dev-readers` | See secret names and dates, never values |
| Secret | `demo-api-key` (a fake value) | Practise versions, expiry, soft delete, recovery |

### Words you'll hear in this module

| Term | Plain-English meaning |
|---|---|
| **Microsoft Entra ID** | Azure's identity service (formerly Azure Active Directory) |
| **Authentication (AuthN)** | Proving who you are: sign-in, a password, a certificate, a token |
| **Authorization (AuthZ)** | Deciding what you may do: RBAC role assignments |
| **User** | A person's identity |
| **Group** | A set of identities. Assign roles to groups; manage membership instead of permissions |
| **App registration** | The definition of an application in Entra ID |
| **Service principal** | An application's identity in a tenant; needs a secret or certificate to sign in |
| **Managed identity** | An identity Azure creates and rotates for a resource. **No secret exists**, so none can leak |
| **System-assigned** | A managed identity tied to one resource's lifecycle |
| **User-assigned** | A managed identity that's its own resource, shareable, survives re-creation |
| **Access token** | A short-lived (about 1 hour) signed proof of identity, issued by Entra ID for one **audience** |
| **Key Vault** | A managed service for **secrets**, **keys** and **certificates** |
| **Secret version** | Every update creates a new version; old versions remain until deleted |
| **Soft delete** | Deleted secrets and vaults are recoverable for a retention period |
| **Purge protection** | Even an administrator can't permanently delete before retention ends |

---

## 2. Why do we need it? The business problem

Kestrel Retail's previous team made three mistakes that each became an incident:

1. **The SQL password was in a notebook** committed to Git. A contractor's laptop was stolen; the repository was on it. Every database had to be re-credentialed over a weekend.
2. **Pipelines ran as a person.** When that engineer left and her account was disabled, every nightly load failed.
3. **Access was given person by person.** After two years, nobody could say who had access to what, and the auditor's question "who can read customer data?" took three weeks to answer.

The fixes are the subject of this module:

| Problem | Fix |
|---|---|
| Secrets in code | Secrets in **Key Vault**, read at run time |
| Pipelines running as people | **Managed identities** (no password at all) |
| Person-by-person access | **Groups** + role assignments at the right scope |

---

## 3. Real-world example

A nightly pipeline at Kestrel:

```
Data Factory (runs as managed identity id-lakehouse-pipelines)
   │ 1. "I need the POS database password"
   │    asks Entra ID for a token for Key Vault  ──▶  Entra ID: token (1 hour, audience = vault.azure.net)
   │ 2. presents the token to Key Vault         ──▶  Key Vault checks RBAC:
   │                                                 id-lakehouse-pipelines has "Secrets User" → allowed
   │ 3. receives the secret value, in memory only
   │ 4. connects to the POS database
   └─ no password ever stored in the pipeline, the code, or Git
```

When the database password changes, someone creates a **new version** in Key Vault. Pipelines read "the latest version" and keep working, without any deployment.

---

## 4. Concepts in depth

### 4.1 Identities: who is asking?

| Identity | Has a secret? | Who manages it | Use for |
|---|---|---|---|
| User | Password (+ MFA) | The person | People |
| Group | — | Admins / owners | Granting access to many identities |
| Service principal | Client secret or certificate | You (rotation is your job) | Apps outside Azure, CI/CD (Module 18 uses federated credentials instead) |
| Managed identity | **None visible** | Azure | Anything running **in** Azure: Data Factory, Databricks, Functions, VMs |

**Rule of thumb:** if the code runs in Azure, use a managed identity. If it runs outside Azure, use workload identity federation where possible, then a certificate, and a client secret only as a last resort.

### 4.2 Tokens: how identity is proven

When anything calls Azure, it first gets an **access token** from Entra ID, then sends it with each request. The token says:

- **who** (object ID of the user, service principal or managed identity),
- **for which audience** (e.g. `https://vault.azure.net`, `https://storage.azure.com`, `https://management.azure.com`),
- **until when** (usually about an hour).

A token for one audience is useless for another. That's why the same identity needs both a control-plane token (to manage resources) and a data-plane token (to read a secret or a file).

### 4.3 Key Vault in depth

| Object | What it holds | Example |
|---|---|---|
| **Secret** | Any string up to 25 KB | Database password, API key, connection string |
| **Key** | A cryptographic key that never leaves the vault | Encryption key for storage (customer-managed keys) |
| **Certificate** | An X.509 certificate with its private key, plus renewal | TLS certificate, service principal certificate |

**Secret names:** letters, digits and hyphens only (`sql-admin-password`, not `sql_admin_password`). Names are case-insensitive.

**Versions:** each update creates a new version with its own ID. You can disable an old version, set activation and expiry dates, and add a content type (a note about what the value is).

**Two permission models:**

| | Vault access policies (legacy) | **Azure RBAC** (recommended) |
|---|---|---|
| Where | A list inside the vault | Standard role assignments, like everything else |
| Granularity | Whole vault | Vault **or a single secret** |
| Auditing | Separate | Same tooling as all other access |
| Creator gets access automatically? | Yes | **No**: you must assign yourself a data role |

**Data-plane roles (RBAC model):**

| Role | Can |
|---|---|
| Key Vault Administrator | Everything on secrets, keys and certificates |
| Key Vault Secrets Officer | Create, update, delete, read secrets |
| **Key Vault Secrets User** | **Read** secret values (pipelines, apps) |
| Key Vault Reader | Read **metadata only**: names, versions, dates; **never values** |

**Recovery:**

- **Soft delete** is always on. A deleted secret goes to *Manage deleted secrets* for the retention period (7–90 days, set when the vault is created) and can be **recovered**.
- **Purge protection** (optional, can't be turned off once on) prevents permanent deletion before the retention period ends, even by an Owner. **Production vaults should have it on.** This learning vault leaves it off so you can clean up.
- A deleted **vault** keeps its name reserved during retention.

### 4.4 Granting access the senior way

1. **Groups, not people.** Assign roles to `grp-...`; manage who's in the group.
2. **Narrowest scope.** A pipeline that needs one secret gets *Secrets User* on that secret, not the vault.
3. **Separate vaults per environment** (dev, test, prod), and often per application. A vault is a security boundary.
4. **Read-only for workloads.** Pipelines never need *Secrets Officer*.
5. **Short-lived standing access.** Production admin roles via just-in-time elevation (Privileged Identity Management) in real companies.

---

## 5. Portal steps (summary)

| Task | Where |
|---|---|
| Create a group and add members | **Microsoft Entra ID → Groups → New group** |
| Replace a user's role with a group's | Resource group → **Access control (IAM)** |
| Create a key vault | **Key vaults → + Create** (Access configuration: **Azure role-based access control**) |
| Grant yourself secret management | Key vault → **Access control (IAM) → Add role assignment** → *Key Vault Secrets Officer* |
| Create a secret and versions | Key vault → **Objects → Secrets → + Generate/Import**, then **+ New Version** |
| Grant access to one secret | Secret → **Access control (IAM)** |
| Recover a deleted secret | Key vault → **Secrets → Manage deleted secrets** |
| Find the tenant ID | **Microsoft Entra ID → Overview** |

---

## 6. Practical implementation

| File | Purpose |
|---|---|
| `breakfix/module-02/read_secret_broken.py` | A 20-line Python program that signs in **as you** and reads `demo-api-key`. It has three bugs. You fix it in Lab Part 8 |

Everything else is done by hand in the portal.

---

## 7. Explanation: the important ideas behind the clicks

**Why does the Owner fail to read a secret?** Owner is a **control-plane** role: it manages the vault resource. Reading a secret's value is a **data-plane** operation, which with the RBAC model needs a *Key Vault Secrets …* role. This separation lets a platform team manage vaults without seeing what's inside them.

**Why a fake secret?** Learning material is public. `demo-api-key` holds a made-up value, so nothing real is ever at risk. Real passwords arrive in Module 6, typed directly into the vault.

**Why InteractiveBrowserCredential in the Python program?** It signs in as **you** through a browser, so there's no password or key in the code or on disk. In Azure, the same code would use `ManagedIdentityCredential` and need no sign-in at all.

---

## 8. Expected output

- `de.reader` has **Reader** on the resource group **through the group**; the direct assignment is gone.
- Key vault `kv-lakehouse-dev-<xx>` exists in Central India, tagged, with **Azure RBAC**.
- Before your role assignment: `The operation is not allowed by RBAC` when you open Secrets. After it: you can create secrets.
- `demo-api-key` has **two versions**; the first is **disabled**.
- `id-lakehouse-pipelines` has *Key Vault Secrets User* on the vault.
- `de.reader` sees both secret **names** (Key Vault Reader via the group) but can read the **value** of `demo-api-key` only.
- A deleted secret was recovered from *Manage deleted secrets*.
- Your fixed Python program prints the secret's name, version and value **length** only.

---

## 9. Common errors

| Message | Cause | Fix |
|---|---|---|
| `The operation is not allowed by RBAC. If role assignments were recently changed, please wait several minutes for role assignments to become effective.` | No data-plane role, or it's still propagating | Assign a *Key Vault Secrets …* role; wait up to ~10 minutes; refresh |
| `RequestDisallowedByPolicy` creating the vault | Module 1 policies: wrong region or missing `env` tag | Central India + `env` tag |
| `The vault name '...' is already in use` | Names are global, or your own deleted vault still reserves it | Another name, or *Key vaults → Manage deleted vaults → Recover/Purge* |
| `(BadParameter) ... secret name is invalid` | Underscores or other characters in the name | Letters, digits, hyphens |
| `Failed to resolve '...vault.azure.com'` | Wrong DNS suffix | `https://<name>.vault.azure.net` |
| `AADSTS50020` / user account from identity provider does not exist in tenant | Signed in to the wrong tenant (common with personal Microsoft accounts) | Pass your tenant ID to the credential |
| `Forbidden ... Caller is not authorized` (from code) | The signed-in identity lacks the data role | Same as the first row |

---

## 10. Verify the AI

A developer asked an AI assistant: *"How should our Databricks notebooks get the POS database password?"* It answered:

```python
# config.py - committed to the repo for convenience
POS_DB_PASSWORD = "Kestrel@2024"

# or, more securely, read it from Key Vault:
from azure.identity import ClientSecretCredential
cred = ClientSecretCredential(tenant_id="…", client_id="…", client_secret="w~8Q…")   # app registration
client = SecretClient("https://kv-kestrel.vault.azure.net", cred)
pwd = client.get_secret("pos_db_password").value
print(f"Connecting with password {pwd}")
```

> *"Give the app registration the **Key Vault Administrator** role on the vault so it never gets permission errors. Use one vault for dev and prod to keep things simple. Turn off soft delete so old secrets don't pile up."*

Find **at least seven problems** before opening the answer.

<details>
<summary>Answer (open after trying)</summary>

| # | Problem | Better |
|---|---|---|
| 1 | Password in a committed file | Only in Key Vault |
| 2 | Client secret in code: a secret to protect the secret | Managed identity (in Azure), or federated credentials |
| 3 | `print` of the password | Never log secret values; log name/version only |
| 4 | Secret name with underscores | Hyphens: `pos-db-password` |
| 5 | Key Vault Administrator for a reader | *Key Vault Secrets User*, ideally on that one secret |
| 6 | One vault for dev and prod | One vault per environment (security boundary) |
| 7 | "Turn off soft delete" | It can't be turned off, and shouldn't be; production also needs purge protection |
| 8 | Real-looking password in an AI chat and in code | Treat it as leaked: rotate immediately |
| 9 | (Databricks specific) | Use a Key Vault-backed secret scope / Unity Catalog credentials (Module 10) |

</details>

---

## 11. Practice assignment

**A. Build** (follow the [lab](02-lab-identity-and-secrets.md))

1. Complete Parts 1–9 of the lab.

**B. Understand**

2. You are **Owner** of the subscription, yet the vault refused to show secrets. Explain in two sentences, using "control plane" and "data plane".
3. Why did you move `de.reader`'s Reader role to a group? What changes for the next new joiner?
4. Compare *Key Vault Reader* and *Key Vault Secrets User*. Which would you give an auditor, which a pipeline?
5. A pipeline reads `sql-admin-password` without a version. The password is rotated by creating a new version. What happens to the pipeline, and why is that the desired behaviour?
6. Purge protection: why off in this lab, why on in production? What can't you do once it's on?
7. System-assigned vs user-assigned managed identity: which did you create in Module 1, and why is it the better choice for a platform where resources may be re-created?

**C. Break-fix**

8. Fix `breakfix/module-02/read_secret_broken.py`. For each of the three bugs: symptom, cause, fix.

**D. Verify the AI**

9. Do section 10.

**E. Senior lens**

10. A developer tells you on Friday evening: "I committed the production SQL password to our GitHub repository two days ago; I've deleted the file now." List what you do, in order, in the next hour. (Hint: deleting the file is not enough.)

When finished, reply with your answers to **2–10** and **"Module 2 done"**.

---

## 12. Interview questions

**Beginner**

1. **What is a managed identity?** An identity in Entra ID that Azure creates and manages for a resource; credentials are handled by Azure, so no secret is stored in code or configuration.
2. **Authentication vs authorization?** Who you are vs what you may do. Entra ID authenticates; RBAC (or access policies) authorizes.
3. **What does Key Vault store?** Secrets, keys and certificates, with access control, versioning, soft delete and auditing.

**Mid-level**

4. **System- vs user-assigned managed identity?** Lifecycle tied to one resource vs independent resource, shareable, pre-provisioned roles survive re-creation.
5. **Key Vault access policies vs RBAC?** Vault-level list vs standard Azure role assignments with secret-level scope and unified auditing; RBAC is recommended.
6. **How do you rotate a secret without breaking pipelines?** Create a new version; consumers read the latest; use expiry dates and Event Grid near-expiry events to drive rotation; overlap old and new credentials at the source during the switch.

**Senior / lead**

7. **Design secret management for dev, test and prod across Data Factory and Databricks.** Vault per environment; managed identities with Secrets User at the narrowest scope; no secrets in code or ARM templates (Key Vault references); purge protection on prod; private endpoints and firewall for prod vaults; diagnostic logs to Log Analytics with alerts on access failures; rotation process with owners.
8. **A secret leaked to a public repository. Walk through your response.** Rotate/revoke at the source immediately (the leak is permanent once pushed); update Key Vault with a new version; check sign-in and access logs for misuse; purge from Git history and invalidate caches/forks where possible; enable secret scanning and push protection; post-incident review.
9. **Why do people still use service principals with secrets, and how do you move away?** Code running outside Azure, legacy tools. Replace with workload identity federation (e.g. GitHub OIDC), certificates, or move workloads into Azure with managed identities; inventory and expire existing secrets.

---

➡️ Next: **Module 3: Storage for analytics** (ADLS Gen2, containers, hierarchical namespace, ACLs, lifecycle)
