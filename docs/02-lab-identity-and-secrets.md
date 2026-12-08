# Module 2 Lab: Identity and Secrets

> **Manual first:** everything in the Azure portal, plus one short Python program you fix and run on your laptop.
> **Time:** about 2 hours · **Cost:** a few paise (Key Vault operations).
> **Theory first:** [Module 2](02-identity-and-secrets.md).
> **Before you start:** Module 1 is done. You'll need a private browser window again (for `de.reader`), and Python 3.10+ on your laptop for Part 8 ([python.org](https://www.python.org/downloads/), tick *Add python.exe to PATH* when installing on Windows).

## How to read the pictures

Simplified illustrations, not screenshots: labels can differ a little, **field names and values** are what matter.

| Symbol | Meaning |
|---|---|
| 🔴 **1**, **2**, **3** | Look at or do that, in that order |
| ✅ **Check** | What you should see |
| ⚠️ **If it fails** | Common problem and fix |
| 🔒 **Secret** | Never screenshot, paste into chat, or commit |
| 💥 **Break it** | Cause an error on purpose, read it, fix it |

## Values used in this lab

| Item | Value |
|---|---|
| Group | `grp-lakehouse-dev-readers` |
| Key vault | `kv-lakehouse-dev-<your initials>` (3–24 characters, globally unique) e.g. `kv-lakehouse-dev-kn` |
| Secret | `demo-api-key`, values `demo-value-v1` then `demo-value-v2` (fake, on purpose) |
| Second secret | `demo-other-secret`, value `demo-other-value` (fake) |

---

## Progress checklist

- [ ] Part 1: Move `de.reader` from a direct role to a group
- [ ] Part 2: Create the key vault (Azure RBAC)
- [ ] Part 3: 💥 Break it: Owner can't read secrets
- [ ] Part 4: Give yourself *Key Vault Secrets Officer*, create secrets and versions
- [ ] Part 5: Give the pipelines identity read access
- [ ] Part 6: 💥 Break it: access to one secret only, as `de.reader`
- [ ] Part 7: Delete and recover a secret
- [ ] Part 8: Break-fix: read the secret from your laptop
- [ ] Part 9: Verify the AI, report back

---

## Part 1: Move `de.reader` from a direct role to a group

### 1a. Create the group

1. Search **Microsoft Entra ID** → **Manage → Groups** → **New group**.

![New group](images/module-02/01-new-group.png)

   | Field | Value |
   |---|---|
   | Group type | Security |
   | Group name | `grp-lakehouse-dev-readers` |
   | Group description | `Read-only access to the lakehouse dev environment` |
   | Membership type | Assigned |
   | Owners | You |
   | Members | **DE Reader (test)** |

2. **Create**.

### 1b. Assign the role to the group, remove the direct assignment

1. **rg-lakehouse-dev-cin → Access control (IAM) → + Add → Add role assignment** → **Reader** → Members: **grp-lakehouse-dev-readers** (type *Group*) → **Review + assign**.
2. **Role assignments** tab → tick the row *DE Reader (test) · Reader* (type **User**) → **Delete** → **Yes**.

✅ **Check:** the Reader row now shows the **group**. *Check access* → search `DE Reader` → it still has **Reader**, inherited *via group membership*.

**Why:** next time someone joins, you add them to the group. No new role assignment, nothing to forget when they leave.

---

## Part 2: Create the key vault

1. Search **Key vaults** → **+ Create**.

![Create key vault](images/module-02/02-create-kv.png)

2. **Basics**:

   | Field | Value |
   |---|---|
   | Resource group | `rg-lakehouse-dev-cin` |
   | Key vault name | `kv-lakehouse-dev-<your initials>` |
   | Region | Central India |
   | Pricing tier | Standard |
   | Days to retain deleted vaults | 7 |
   | Purge protection | **Disable** purge protection (learning vault; production: enable) |

3. **Access configuration** tab: Permission model **Azure role-based access control (recommended)**. Leave the resource-access checkboxes unticked.
4. **Networking**: *Enable public access* ✅, *All networks* (Module 19 locks this down).
5. **Tags**: `project=lakehouse`, `env=dev`, `owner=<initials>`, `costcenter=learning`.
6. **Review + create** → **Create**.

✅ **Check:** deployment succeeded. **Overview** shows *Vault URI* `https://kv-lakehouse-dev-xx.vault.azure.net/` (note the `.net`).

⚠️ **If it fails:** `RequestDisallowedByPolicy` → region or `env` tag (your Module 1 policies working as designed). `already in use` → choose another name.

---

## Part 3: 💥 Break it: Owner can't read secrets

1. In the vault: **Objects → Secrets**.

![Not allowed by RBAC](images/module-02/03-not-allowed-by-rbac.png)

✅ **Check (it should fail):**

```
The operation is not allowed by RBAC. If role assignments were recently changed,
please wait several minutes for role assignments to become effective.
```

You created the vault and you're **Owner** of the subscription, yet you can't list secrets. Owner is a **control-plane** role; secrets are **data plane**. With the RBAC permission model, nobody, not even the creator, gets data access automatically.

---

## Part 4: Give yourself *Key Vault Secrets Officer*, create secrets and versions

### 4a. The role

1. Vault → **Access control (IAM)** → **+ Add → Add role assignment**.

![Secrets Officer](images/module-02/04-secrets-officer.png)

2. **Role**: search `Key Vault Secrets Officer` → select → **Next**.
3. **Members**: *User, group, or service principal* → **+ Select members** → **you** → **Review + assign**.
4. Wait 1–5 minutes, then reopen **Secrets**.

✅ **Check:** the list opens (empty).

### 4b. A secret with two versions

1. **+ Generate/Import**:

   | Field | Value |
   |---|---|
   | Upload options | Manual |
   | Name | `demo-api-key` |
   | Secret value | `demo-value-v1` (fake) |
   | Content type | `Fake API key for Module 2` |
   | Set expiration date | ✅ one year from today |

2. **Create**. Then open `demo-api-key` → **+ New Version** → value `demo-value-v2` → **Create**.

![Secret versions](images/module-02/05-secret-versions.png)

3. Click the **older** version → **Enabled: No** → **Apply**.

✅ **Check:** two versions; the current one enabled, the older one disabled. Click the current version → **Show Secret Value**: `demo-value-v2`.

4. Create a second secret `demo-other-secret` with value `demo-other-value` (used in Part 6).

---

## Part 5: Give the pipelines identity read access

1. Vault → **Access control (IAM)** → **Add role assignment** → **Key Vault Secrets User** → **Next**.
2. Members: **Assign access to: Managed identity** → **+ Select members** → Managed identity: *User-assigned managed identity* → **id-lakehouse-pipelines** → **Select** → **Review + assign**.

✅ **Check:** **Role assignments** lists `id-lakehouse-pipelines` · *Key Vault Secrets User* · *This resource*.

You can't test it yet: a managed identity only works from Azure compute. **Module 7** proves it, when Data Factory reads a secret through this identity.

---

## Part 6: 💥 Break it: access to one secret only, as `de.reader`

### 6a. Metadata for the group, one value for the user

First, let the readers' group **see secret names** (not values): vault → **Access control (IAM)** → **Add role assignment** → **Key Vault Reader** → Members: **grp-lakehouse-dev-readers** → **Review + assign**.

Then grant one secret's **value** to `de.reader`:

1. Vault → **Secrets** → open **demo-api-key** → left menu **Access control (IAM)** (this is the secret's own IAM).

![Secret-level IAM](images/module-02/06-secret-scope.png)

2. **+ Add → Add role assignment** → **Key Vault Secrets User** → Members: **DE Reader (test)** → **Review + assign**.

✅ **Check:** the assignment's scope is **This resource** (the secret), not the vault.

### 6b. Test as `de.reader`

1. Private window → **portal.azure.com** → sign in as `de.reader`.
2. Search **Key vaults**.

✅ **Check (surprise):** the vault **is** visible, because `de.reader` has **Reader** on the resource group through the group (control plane).

3. Open the vault → **Secrets**.

✅ **Check:** both secret **names** are listed (*Key Vault Reader* through the group: metadata only).

4. Open **demo-api-key** → current version → **Show Secret Value**.

✅ **Check:** the value shows (`demo-value-v2`): *Secrets User* on this one secret.

5. Open **demo-other-secret** → current version → **Show Secret Value**.

✅ **Check (it should fail):** an RBAC / not-authorized message. The name is visible, the **value** isn't. One secret's value, nothing else.

6. Close the private window.

---

## Part 7: Delete and recover a secret

1. Vault → **Secrets** → **demo-other-secret** → **Delete** → **Yes**.
2. **Manage deleted secrets**.

![Recover](images/module-02/07-recover-secret.png)

3. Tick **demo-other-secret** → **Recover**.

✅ **Check:** it's back under Secrets, with its value intact.

4. (Optional) Delete it again → *Manage deleted secrets* → **Purge** → it's gone for good. With purge protection **on**, this button wouldn't work until the retention period ended.

---

## Part 8: Break-fix: read the secret from your laptop

You sign in as **yourself**: your *Key Vault Secrets Officer* role allows reading.

### 8a. Setup (once)

1. Find your **tenant ID**: **Microsoft Entra ID → Overview → Tenant ID**. 🔒 Not a password, but keep it out of public places.
2. On the laptop, open PowerShell (or a terminal) in your copy of the repository (clone it or download the file from GitHub), then:

   ```powershell
   pip install azure-identity azure-keyvault-secrets
   $env:KV_NAME = "kv-lakehouse-dev-kn"          # your vault name
   $env:AZURE_TENANT_ID = "<your tenant ID>"
   copy breakfix\module-02\read_secret_broken.py my_read_secret.py
   python my_read_secret.py
   ```

3. A browser opens: sign in with **your** account.

![Python break-fix](images/module-02/08-python-breakfix.png)

### 8b. Fix it

Fix one error at a time, rerun, and write down symptom → cause → fix. Then open the answers.

<details>
<summary>Answer key: bug 1</summary>

**Symptom:** a connection error such as `ServiceRequestError ... Failed to resolve 'kv-lakehouse-dev-kn.vault.azure.com'` (or *getaddrinfo failed*).

**Cause:** Key Vault's DNS suffix in public Azure is **`.vault.azure.net`**. `.vault.azure.com` doesn't exist, so the request never leaves your laptop.

**Fix:** `vault_url=f"https://{VAULT_NAME}.vault.azure.net"`. Even better: copy the *Vault URI* from the vault's Overview into an environment variable instead of building it.

</details>

<details>
<summary>Answer key: bug 2</summary>

**Symptom:** an `HttpResponseError` from the vault saying the secret name is invalid (`BadParameter`), or `SecretNotFound`, depending on the SDK version.

**Cause:** `demo_api_key` uses underscores. Secret names allow only letters, digits and **hyphens**. The secret is `demo-api-key`.

**Fix:** `SECRET_NAME = "demo-api-key"`.

</details>

<details>
<summary>Answer key: bug 3 (the dangerous one)</summary>

**Symptom:** none. The program prints the secret value. That's the bug.

**Cause:** `print("Value  :", secret.value)` writes the secret to the console, which ends up in terminal history, CI logs and screenshots.

**Fix:** never output a secret; prove you have it without revealing it:

```python
print("Secret :", secret.name)
print("Version:", secret.properties.version)
print("Length :", len(secret.value))          # 13 for demo-value-v2
print("Updated:", secret.properties.updated_on)
```

</details>

✅ **Check:** your fixed copy prints name, version, length **13**, and the update time.

⚠️ **If it fails:** `AADSTS50020` or *user does not exist in tenant* → `AZURE_TENANT_ID` is missing or wrong. `Forbidden` → your *Secrets Officer* role isn't active yet (wait) or you signed in with another account.

---

## Part 9: Verify the AI, report back

1. Do **section 10** of the [theory page](02-identity-and-secrets.md#10-verify-the-ai).
2. Reply with your answers to **2–10** from [section 11](02-identity-and-secrets.md#11-practice-assignment), your fixed Python program, and **"Module 2 done"**. (Crop addresses; never paste your tenant or subscription ID.)

---

## Cost and clean-up

- Key Vault Standard: billed per 10,000 operations; this lab uses a few dozen (paise). Secrets themselves cost nothing to store.
- **Keep everything.** Module 6 stores real database passwords in this vault; Module 7 reads them with `id-lakehouse-pipelines`.
- `demo-api-key` and `demo-other-secret` can stay (fake values), or be deleted.
- If you ever delete the vault, its name stays reserved for 7 days unless you purge it (*Key vaults → Manage deleted vaults*).
