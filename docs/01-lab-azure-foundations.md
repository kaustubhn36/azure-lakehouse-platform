# Module 1 Lab: Azure Foundations by Hand

> **Who is this for?** Complete beginners. Everything is done **by hand in the Azure portal**: no Cloud Shell, no CLI, no scripts.
> **Time:** about 2 hours (including a 30-minute wait for policies, used for other parts) · **Cost:** nothing.
> **Theory first:** [Module 1](01-azure-foundations.md) explains scopes, RBAC, Policy and budgets. This page is the hands-on part.
> **Before you start:** an Azure subscription where you are **Owner**, and a browser that can open a private (InPrivate / Incognito) window.

## How to read the pictures

The pictures are **simplified illustrations**, not real screenshots. The portal changes often, so labels and positions can differ a little; the **field names and values** are what matter.

| Symbol | Meaning |
|---|---|
| 🔴 **1**, **2**, **3** | Red numbered circles: look at or do that, in that order |
| ✅ **Check** | What you should see when the step worked |
| ⚠️ **If it fails** | The most common problem and the fix |
| 🔒 **Secret** | Never screenshot, paste into chat, or commit this value |
| 💥 **Break it** | You cause an error on purpose, read it, and fix it |

## Values used in this lab

Write these down once; every later module uses them.

| Item | Value |
|---|---|
| Region | **Central India** (`centralindia`, short code `cin`) |
| Resource group | `rg-lakehouse-dev-cin` |
| Tags | `project=lakehouse`, `env=dev`, `owner=<your initials>`, `costcenter=learning` |
| Budget | `budget-lakehouse-monthly`, ₹1,000 per month |
| Managed identity (created in Part 5) | `id-lakehouse-pipelines` |
| Test user | `de.reader` (display name *DE Reader (test)*) |

---

## Progress checklist

- [ ] Part 1: Look at your subscription and your own access
- [ ] Part 2: Create the resource group, with tags
- [ ] Part 3: Create the budget and alerts
- [ ] Part 4: Assign two policies (then they need ~30 minutes)
- [ ] Part 5: Create a test user and give it Reader *(while the policies activate)*
- [ ] Part 6: 💥 Break it: sign in as the test user and hit `AuthorizationFailed`
- [ ] Part 7: 💥 Break it: let the policies reject a wrong region and a missing tag, then create a compliant resource
- [ ] Part 8: Resource Graph Explorer and the break-fix queries
- [ ] Part 9: Read the Activity log, Verify the AI, report back

---

## Part 1: Look at your subscription and your own access

1. Sign in at **portal.azure.com**. In the top search bar type **Subscriptions** and open it.
2. Open your subscription.

![Subscription overview](images/module-01/01-subscription-overview.png)

3. On **Overview**, note:
   - **Offer** (e.g. *Free Trial* or *Pay-As-You-Go*). A Free Trial has a spending limit; pay-as-you-go doesn't.
   - **Subscription ID**: 🔒 not a password, but keep it out of public places (this repository, screenshots you share).
4. Left menu → **Access control (IAM)** → **Check access** → **View my access**.

✅ **Check:** you have **Owner** on the subscription. Everything in this lab needs it.

5. Left menu → **Resource groups** (or search *Resource groups*). If resource groups from earlier experiments still exist and you don't need them, select → **Delete resource group** → type the name → **Delete**.
6. Search **Budgets**. If an old budget exists for something you've deleted, open it → **Delete budget**.

⚠️ **If it fails:** *You don't have access*: you're signed in to a different directory. Top-right → your account → **Switch directory** → the one with your subscription.

---

## Part 2: Create the resource group, with tags

1. Search **Resource groups** → **+ Create**.

![Create resource group](images/module-01/02-create-rg.png)

2. **Basics** tab:

   | Field | Value |
   |---|---|
   | Subscription | Your subscription |
   | Resource group | `rg-lakehouse-dev-cin` |
   | Region | **(Asia Pacific) Central India** |

3. **Tags** tab: add four tags (name → value):

   | Name | Value |
   |---|---|
   | `project` | `lakehouse` |
   | `env` | `dev` (lowercase: values are case-sensitive) |
   | `owner` | your initials, e.g. `kn` |
   | `costcenter` | `learning` |

4. **Review + create** → **Create**.

✅ **Check:** open the resource group → **Overview** shows *Location: Central India*, and **Tags** shows all four.

**Why these values?** The name follows `rg-<workload>-<env>-<region>` (theory 4.2). The region matters because every later resource will be created next to the data. The tags make this project's cost visible in Cost analysis.

---

## Part 3: Create the budget and alerts

1. Search **Budgets** (under *Cost Management*). Make sure the **Scope** at the top is your **subscription** (click *Scope* to change it).
2. **+ Add**.

![Budget alerts](images/module-01/03-budget.png)

3. **Create a budget**:

   | Field | Value |
   |---|---|
   | Name | `budget-lakehouse-monthly` |
   | Reset period | Monthly |
   | Creation date / Expiration date | Today / two years from now |
   | Budget amount | `1000` (₹) |

   Optional, for a project-only view: **Add filter** → *Resource group name* = `rg-lakehouse-dev-cin`. Without the filter, the budget covers the whole subscription (better as a safety net).

4. **Next** → **Set alerts**:

   | Type | % of budget | Action |
   |---|---|---|
   | Actual | 50 | email |
   | Actual | 80 | email |
   | Forecasted | 100 | email |

   **Alert recipients (email):** your email address.

5. **Create**.

✅ **Check:** the budget is listed with amount ₹1,000. Current spend may show ₹0 or a small amount; cost data can lag by several hours.

**Remember:** a budget **only sends emails**. It never stops a resource. You stay in control by reading the alerts and cleaning up.

---

## Part 4: Assign two policies

You'll make Azure itself refuse (a) resources outside Central India and (b) resources without an `env` tag, inside this resource group only.

### 4a. Allowed locations

1. Search **Policy** → left menu **Authoring → Assignments** → **Assign policy**.

![Assign policy](images/module-01/04-assign-policy.png)

2. **Basics**:

   | Field | Value |
   |---|---|
   | Scope | Click **…** → your subscription → Resource group **rg-lakehouse-dev-cin** → **Select** |
   | Policy definition | Click **…** → search `Allowed locations` → choose the one named exactly **Allowed locations** (type *Built-in*) → **Add** |
   | Assignment name | `Allowed locations - lakehouse dev` |
   | Policy enforcement | **Enabled** |

3. **Parameters** tab: untick *Only show parameters that need input* if needed → **Allowed locations** → select **Central India** only.
4. **Non-compliance messages** tab: `Lakehouse resources must be in Central India (data residency).`
5. **Review + create** → **Create**.

### 4b. Require a tag on resources

Repeat **Assign policy** with:

| Field | Value |
|---|---|
| Scope | Resource group **rg-lakehouse-dev-cin** |
| Policy definition | **Require a tag on resources** (Built-in) |
| Assignment name | `Require env tag - lakehouse dev` |
| Parameters → Tag Name | `env` |
| Non-compliance message | `Every lakehouse resource needs an env tag (dev, test or prod).` |

✅ **Check:** **Policy → Assignments**, filter *Scope* to the resource group: both assignments are listed.

⏱️ New assignments take **up to about 30 minutes** to be enforced. Do Parts 5 and 6 now, then come back for Part 7.

---

## Part 5: Create a test user and give it Reader

### 5a. Create the user

1. Search **Microsoft Entra ID** → left menu **Manage → Users** → **+ New user → Create new user**.

![New user](images/module-01/05-new-user.png)

2. **Basics**:

   | Field | Value |
   |---|---|
   | User principal name | `de.reader` @ *(your directory's domain, e.g. yourname.onmicrosoft.com)* |
   | Display name | `DE Reader (test)` |
   | Password | **Auto-generate password**: copy it now 🔒 (you need it once, in Part 6) |
   | Account enabled | ✅ |

3. **Review + create** → **Create**.

### 5b. Give it Reader on the resource group

1. Open **rg-lakehouse-dev-cin** → **Access control (IAM)** → **+ Add → Add role assignment**.

![Role assignment](images/module-01/06-role-assignment.png)

2. **Role** tab → **Job function roles** → search `Reader` → select **Reader** → **Next**.
3. **Members** tab: *Assign access to* **User, group, or service principal** → **+ Select members** → search `DE Reader` → **Select** → **Next**.
4. **Review + assign**.

✅ **Check:** **Access control (IAM) → Role assignments**: *DE Reader (test)* has **Reader** at scope *This resource*. You have **Owner** with scope *Subscription (Inherited)*. That's inheritance in action.

---

## Part 6: 💥 Break it: sign in as the test user

1. Open a **private browser window** (Ctrl+Shift+N in Chrome/Edge). Go to **portal.azure.com** and sign in as `de.reader@...` with the generated password.
2. You'll be asked to **change the password**: choose a new one 🔒. If it asks to set up multi-factor sign-in, follow it or choose *Skip for now* if offered.
3. Search **Resource groups**.

✅ **Check:** the test user sees **only** `rg-lakehouse-dev-cin` (its role is on that resource group alone).

4. Open the resource group → **+ Create** → search **Storage account** → **Create**. Fill in: resource group `rg-lakehouse-dev-cin`, name `streadertest<your initials>`, region Central India. **Review + create**.

![Authorization failed](images/module-01/07-authorization-failed.png)

✅ **Check (it should fail):** validation fails with an error like:

```
The client 'de.reader@...' with object id '...' does not have authorization to perform action
'Microsoft.Resources/deployments/validate/action' over scope '/subscriptions/.../resourceGroups/rg-lakehouse-dev-cin/...'
or the scope is invalid.
```

**Read it like a senior engineer:**

| Part of the message | Tells you |
|---|---|
| `The client 'de.reader@...'` | **Who** was refused |
| `does not have authorization to perform action 'Microsoft.Resources/deployments/validate/action'` | **What** was refused: the exact permission (Reader has only `*/read`) |
| `over scope '/subscriptions/.../resourceGroups/rg-lakehouse-dev-cin'` | **Where** |

The fix would be a role with that action (e.g. *Contributor*) at that scope. **Don't** fix it: the test user stays a Reader; that's its purpose.

5. Close the private window.

---

## Part 7: 💥 Break it: let the policies reject bad requests

Back in your own (Owner) browser window, ~30 minutes after Part 4.

### 7a. Wrong region

1. Search **Storage accounts** → **+ Create**:

   | Field | Value |
   |---|---|
   | Resource group | `rg-lakehouse-dev-cin` |
   | Storage account name | `stregiontest<your initials>` |
   | Region | **(US) East US** ← wrong on purpose |

2. **Tags** tab: add `env` = `dev` (so only the region is wrong).
3. **Review + create**.

![Policy denied](images/module-01/08-policy-denied.png)

✅ **Check (it should fail):** *Validation failed*, with details containing **`RequestDisallowedByPolicy`**, the assignment name **Allowed locations - lakehouse dev**, and your non-compliance message. Nothing was created, so nothing is billed.

⚠️ **If it doesn't fail:** the assignment isn't enforced yet. Wait 10 more minutes and press *Review + create* again.

### 7b. Missing tag

1. Change **Region** to **Central India**, and **remove** the `env` tag on the Tags tab.
2. **Review + create**.

✅ **Check (it should fail):** `RequestDisallowedByPolicy` from **Require env tag - lakehouse dev**.

3. Press **Cancel**: you don't need a storage account yet (Module 3 creates the real one).

### 7c. A compliant resource

Now create something correct, and free: the managed identity your pipelines will use from Module 2 onwards.

1. Search **Managed Identities** → **+ Create**:

   | Field | Value |
   |---|---|
   | Resource group | `rg-lakehouse-dev-cin` |
   | Region | Central India |
   | Name | `id-lakehouse-pipelines` |

2. **Tags**: `project=lakehouse`, `env=dev`, `owner=<initials>`, `costcenter=learning`.
3. **Review + create** → **Create**.

✅ **Check:** created successfully. The policies allow it because it's in Central India and has an `env` tag. (A user-assigned managed identity costs nothing.)

---

## Part 8: Resource Graph Explorer and the break-fix queries

1. Search **Resource Graph Explorer**. Make sure the scope (top) is your subscription.

![Resource Graph Explorer](images/module-01/09-resource-graph.png)

2. Type this query and press **Run query**:

   ```kusto
   resources
   | where resourceGroup =~ "rg-lakehouse-dev-cin"
   | project name, type, location, tags
   ```

   ✅ **Check:** one row, `id-lakehouse-pipelines`, with your four tags.

3. Resource groups live in a different table:

   ```kusto
   resourcecontainers
   | where type == "microsoft.resources/subscriptions/resourcegroups"
   | project name, location, tags
   ```

4. Now the **break-fix**. Open each file in [`breakfix/module-01/`](../breakfix/module-01) on GitHub, paste it, run it, write down the error or wrong result, and fix it **before** opening the answers.

<details>
<summary>Answer key: 01_missing_tags.kql</summary>

**Symptom:** the query is rejected (a syntax error pointing at the `where` line).

**Cause:** `=` is assignment in KQL (used in `extend`/`project`). Comparison is `==` (case-sensitive) or `=~` (case-insensitive).

**Fix:**

```kusto
resources
| where resourceGroup =~ "rg-lakehouse-dev-cin"
| where isempty(tostring(tags.env))
| project name, type, location
```

**Result:** **no rows**, which is the good outcome: the policy guarantees every resource has `env`. Run it without the second `where` to see the identity.

</details>

<details>
<summary>Answer key: 02_inventory_by_tag.kql</summary>

**Symptom:** runs, returns nothing.

**Cause:** `==` is case-sensitive, and the tag value is `dev`, not `Dev`. Silent wrong results are more dangerous than errors: the query "worked".

**Fix:** `| where tostring(tags.env) =~ "dev"`, or fix the literal to `"dev"`.

**Result:** one row: `microsoft.managedidentity/userassignedidentities`, 1.

**Lesson:** agree on lowercase tag values, and enforce them (a policy with allowed values does that).

</details>

<details>
<summary>Answer key: 03_policy_assignments.kql</summary>

**Symptom:** the query is rejected with an error like *Failed to resolve scalar expression named 'properties'*.

**Cause:** `project` keeps **only** the listed columns. After it, `properties` no longer exists, so the next `where` and `extend` can't use it.

**Fix:** compute everything you need **before** projecting:

```kusto
policyresources
| where type == "microsoft.authorization/policyassignments"
| extend displayName = tostring(properties.displayName),
         scope       = tostring(properties.scope),
         enforcement = tostring(properties.enforcementMode)
| where scope contains "rg-lakehouse-dev-cin"
| project name, displayName, enforcement
```

**Result:** two rows, both `Default` (enforced).

</details>

---

## Part 9: Activity log, Verify the AI, report back

1. Open **rg-lakehouse-dev-cin** → **Activity log**. Set *Timespan* to *Last 24 hours*.

✅ **Check:** you can find:
- **Create role assignment** (by you),
- **Create policy assignment** ×2 (by you; these may show at subscription level, under Policy),
- **Create user assigned identity** (by you, *Succeeded*),
- failed entries for the denied requests, if the portal logged them (validation-only failures are sometimes not recorded). Click a failed entry → **JSON** → find `"code": "RequestDisallowedByPolicy"` or `"AuthorizationFailed"`.

2. Do **section 10** of the [theory page](01-azure-foundations.md#10-verify-the-ai).
3. Reply with your answers to **2–9** from [section 11](01-azure-foundations.md#11-practice-assignment) and **"Module 1 done"**. Include your fixed versions of the three queries. Crop any screenshot so the address bar (subscription ID) isn't visible.

---

## Cost and clean-up

- **Nothing in this module costs money.** Resource groups, budgets, policies, role assignments, users and a user-assigned managed identity are free.
- **Keep everything**: Module 2 uses the resource group, the policies, the managed identity and the test user.
- If you ever restart from scratch: delete the resource group (removes the identity and the role assignment), delete the two policy assignments (Policy → Assignments), delete the budget, and delete the test user (Entra ID → Users).
