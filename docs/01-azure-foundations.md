# Module 1: Azure Foundations by Hand

> **Level 1 · Foundations.** No Azure experience assumed.
> **Goal:** set up the ground every later module stands on, **by hand in the Azure portal**: understand how Azure is organised, put a cost guardrail in place **before** anything costs money, create the project's resource group with a naming and tagging standard, control **who** can do what (RBAC), and control **what** can be created (Azure Policy). Then break it on purpose and fix it.
> **Time:** theory 1.5 hours · lab 2 hours · **Cost:** nothing. No billable resource is created in this module.
> **Hands-on part:** [Module 1 Lab](01-lab-azure-foundations.md)

---

## 1. What is it?

Before a data engineer builds a single pipeline, someone has to decide **where** things live, **who** may touch them, **what** they may create, and **how much** it may cost. In small teams that someone is you.

| What you set up | Name in this project | Why |
|---|---|---|
| Resource group | `rg-lakehouse-dev-cin` | A container for every resource of the dev environment |
| Naming standard | `<type>-<workload>-<env>-<region>` | Names that tell you what, which project, which environment, where |
| Tags | `project`, `env`, `owner`, `costcenter` | Cost reports, ownership, clean-up |
| Budget with alerts | `budget-lakehouse-monthly` | An email before spending surprises you |
| Role assignment (RBAC) | A test user with **Reader** on the resource group | Least privilege, and the errors you'll meet daily |
| Azure Policy | *Allowed locations* + *Require a tag on resources* | Guardrails that stop mistakes before they're created |
| Resource Graph queries | KQL in Resource Graph Explorer | See and audit everything across the subscription |

### Words you'll hear in this module

| Term | Plain-English meaning |
|---|---|
| **Tenant** (Microsoft Entra ID) | Your organisation's identity directory: users, groups, apps. One tenant can have many subscriptions |
| **Subscription** | A billing and access boundary. Every resource belongs to exactly one subscription |
| **Management group** | A folder of subscriptions, to apply access and policy to many at once (large companies) |
| **Resource group (RG)** | A folder of resources that share a lifecycle: created, secured and deleted together |
| **Resource** | One thing you pay for or configure: a storage account, a data factory, a Databricks workspace |
| **Region** | A set of data centres in one geography, e.g. *Central India* |
| **Azure Resource Manager (ARM)** | The single front door for every create, change and delete, whether from the portal, CLI or code |
| **Security principal** | Who: a user, a group, a service principal or a managed identity |
| **Role definition** | What actions are allowed: *Owner*, *Contributor*, *Reader*, or one of hundreds of specific roles |
| **Scope** | Where: management group, subscription, resource group or a single resource |
| **Role assignment** | Principal + role + scope. The only way access is granted in Azure RBAC |
| **Azure Policy** | Rules on **what** may exist (region, tags, SKUs), evaluated by ARM on every request |
| **Policy effect** | What a rule does: *Deny*, *Audit*, *Modify*, *Append*, *DeployIfNotExists* … |
| **Budget** | A spending threshold that sends alerts. It does **not** stop resources |
| **Activity log** | The subscription's audit trail: who did what, when, and whether it failed |
| **KQL** | Kusto Query Language: used by Resource Graph, Log Analytics and Azure Data Explorer |

---

## 2. Why do we need it? The business problem

Kestrel Retail's last attempt at a data platform failed for reasons that had nothing to do with data:

- A contractor created a Databricks workspace in **West Europe** "because it was the default". Customer data left India, and legal stopped the project.
- Resources were named `test1`, `newstorage`, `adf-final-v2`. Nobody knew which were in use, so nobody dared delete anything, and the bill kept growing.
- Everyone was **Owner** of the subscription. An intern deleted the production storage account while cleaning up.
- The first anyone heard of cost was the monthly invoice: three times the plan.

Every one of these is prevented by what you build in this module: a region policy, a naming and tagging standard, least-privilege roles, and a budget with alerts.

---

## 3. Real-world example

A typical company layout for a data platform:

```
Tenant: kestrelretail.onmicrosoft.com  (Entra ID: users, groups, apps)
└── Management group: Kestrel
    ├── Subscription: kestrel-data-dev     ── budget ₹50k/month, policy: India regions only
    │   └── rg-lakehouse-dev-cin            ── tags: project=lakehouse env=dev owner=... costcenter=...
    │       ├── stlakehousedevcin (storage)
    │       ├── adf-lakehouse-dev-cin (data factory)
    │       └── dbw-lakehouse-dev-cin (Databricks)
    ├── Subscription: kestrel-data-test
    └── Subscription: kestrel-data-prod    ── stricter policies, fewer people, Owner only via approval
```

- **Data engineers** are *Contributor* on the dev resource group, *Reader* in prod.
- **Analysts** have *Reader* on gold data only (Module 22 does that properly with Unity Catalog).
- **Pipelines** use **managed identities** with narrow data roles (Module 2), never a person's account.
- **Policies** are assigned at the management group, so a new subscription inherits them automatically.

In this project, one subscription and one resource group play the dev environment. The ideas are identical at scale.

---

## 4. Concepts in depth

### 4.1 The hierarchy, and why scope matters

```
Management group  ──▶  Subscription  ──▶  Resource group  ──▶  Resource
     (many subs)        (billing)          (lifecycle)          (the thing)
```

Access (RBAC) and rules (Policy) assigned at a level are **inherited** by everything below it. Assign *Reader* on a subscription, and the user can read every resource group in it. That's why you assign at the **narrowest scope that does the job**.

**Resource group design rules of thumb:**

- Group by **lifecycle**: things created and deleted together. Dev and prod never share a resource group.
- A resource group has a region (where its metadata lives), but its resources can be in other regions. Policy, not the RG, enforces region.
- Deleting a resource group deletes **everything** in it. That's a feature for clean-up, and a danger in production (use *resource locks* there).

### 4.2 Naming and tagging standards

This project uses the pattern recommended by Microsoft's Cloud Adoption Framework:

| Resource | Abbreviation | Example |
|---|---|---|
| Resource group | `rg` | `rg-lakehouse-dev-cin` |
| Storage account (no dashes, max 24 chars, lowercase) | `st` | `stlakehousedevcin<xx>` |
| Key vault (max 24 chars) | `kv` | `kv-lakehouse-dev-<xx>` |
| Data factory | `adf` | `adf-lakehouse-dev-cin` |
| Databricks workspace | `dbw` | `dbw-lakehouse-dev-cin` |
| Managed identity | `id` | `id-lakehouse-pipelines` |

`cin` is the short code for *Central India*. `<xx>` is your initials, for names that must be unique across all of Azure.

**Tags** are key–value labels on resources and resource groups. They don't affect behaviour; they make cost and ownership visible.

| Tag | Example | Used for |
|---|---|---|
| `project` | `lakehouse` | Group costs by project |
| `env` | `dev` | Separate dev / test / prod costs and rules |
| `owner` | your initials | Who to ask before deleting |
| `costcenter` | `learning` | Which budget pays |

Two traps: **resources don't inherit tags from their resource group** automatically, and tag names are **case-insensitive** but values are **case-sensitive** (`Dev` ≠ `dev`). Policy fixes both (4.5).

### 4.3 Cost guardrails

| Tool | What it does | What it does **not** do |
|---|---|---|
| **Budget** | Sends alerts at % of an amount, on **actual** or **forecasted** cost | Stop or delete anything |
| **Cost analysis** | Shows cost by service, resource, tag, day | Real-time: data lags several hours |
| **Free Trial spending limit** | Stops resources when the trial credit is used up | Exist on pay-as-you-go subscriptions |
| **Resource clean-up** | Deleting what you don't use | Happen automatically |

**Forecast alerts** matter more than actual alerts: a forecast at 100% warns you mid-month that the month will overrun, while there's still time to act.

### 4.4 RBAC: who can do what, where

A **role assignment** = **who** (security principal) + **what** (role definition) + **where** (scope).

| Role | Can do | Can't do |
|---|---|---|
| **Owner** | Everything, including granting access | — |
| **Contributor** | Create, change, delete resources | Grant access to others |
| **Reader** | View everything | Change anything |
| **User Access Administrator** | Manage access only | Change resources |
| Specific roles (e.g. *Storage Blob Data Reader*) | One narrow job | Anything else |

Two planes, a distinction that confuses even experienced people:

- **Control plane** (management): create a storage account, change its settings. *Owner / Contributor / Reader*.
- **Data plane** (contents): read a file, read a secret. *Storage Blob Data …*, *Key Vault Secrets …* roles (Modules 2–3).

An **Owner** of a storage account **cannot read its files** by Entra ID unless also given a data role. This is deliberate.

**Least privilege** is the rule: the smallest role, at the narrowest scope, for the shortest time. Role assignments can take **up to about 10 minutes** to take effect.

### 4.5 Azure Policy: what may exist

RBAC answers *who may act*. Policy answers *is this allowed to exist at all*, even for an Owner.

| Effect | Behaviour | Example |
|---|---|---|
| **Deny** | Request rejected (`RequestDisallowedByPolicy`) | Only Central India allowed |
| **Audit** | Allowed, but marked non-compliant | Report resources without `owner` tag |
| **Modify** | Changes the request (adds or copies a tag) | Inherit `costcenter` from the resource group |
| **DeployIfNotExists** | Creates a companion resource | Turn on diagnostic logs automatically |

**Built-in policies** used in the lab:

- *Allowed locations*: denies resources outside the list. (It ignores resource groups and "global" resources; there's a separate *Allowed locations for resource groups*.)
- *Require a tag on resources*: denies resources without a given tag. (It ignores resource groups; there's a separate *Require a tag on resource groups*.)

A senior engineer's view: **Deny** on tags frustrates people; *Inherit a tag from the resource group if missing* (**Modify**) gives the same result without blocking anyone. You'll use Deny first, because seeing the error teaches more, and the alternative is a stretch assignment.

New assignments can take **up to about 30 minutes** to start being enforced.

### 4.6 Seeing everything: Resource Graph and the Activity log

**Azure Resource Graph Explorer** queries all your resources with **KQL**, in seconds, across subscriptions:

```kusto
resources
| where resourceGroup =~ "rg-lakehouse-dev-cin"
| project name, type, location, tags
```

KQL reads top to bottom: a table, then a pipe `|` before each step. `==` is case-sensitive, `=~` is case-insensitive. The same language powers Log Analytics (Module 17), so every query you learn here pays off later.

The **Activity log** records every control-plane operation, including **failed** ones, with the caller and the reason. It's the first place to look when someone asks "who deleted that?" or "why was my request denied?".

---

## 5. Portal steps (summary)

| Task | Where in the portal |
|---|---|
| Check the subscription and your role | **Subscriptions** → your subscription → **Overview**, **Access control (IAM) → Check access** |
| Create the resource group with tags | **Resource groups → + Create** → *Tags* tab |
| Create the budget | **Cost Management + Billing → Cost Management → Budgets → + Add** |
| Assign policies | **Policy → Assignments → Assign policy** (scope: the resource group) |
| Create a test user | **Microsoft Entra ID → Users → + New user → Create new user** |
| Assign a role | Resource group → **Access control (IAM) → + Add → Add role assignment** |
| Query resources | **Resource Graph Explorer** |
| Audit operations | Resource group → **Activity log** |

---

## 6. Practical implementation

Everything in this module is done by hand. The [lab](01-lab-azure-foundations.md) has the exact values and pictures. The only files in the repository are the break-fix exercises:

| File | What's wrong with it |
|---|---|
| `breakfix/module-01/01_missing_tags.kql` | Meant to list resources without an `env` tag; fails to run |
| `breakfix/module-01/02_inventory_by_tag.kql` | Runs, but returns nothing even though resources exist |
| `breakfix/module-01/03_policy_assignments.kql` | Meant to list policy assignments with their effect; fails to run |

---

## 7. Explanation: the important ideas behind the clicks

**Why a budget comes first.** Every later module creates billable resources. An alert that arrives *before* the money is spent is the cheapest insurance you'll ever buy.

**Why the policy scope is the resource group, not the subscription.** You may have other things in your subscription. Assigning at the resource group protects the project without affecting anything else. In a company, the same policies would sit at the management group.

**Why a test user.** You are Owner, so nothing will ever fail for you. A second identity with **Reader** shows you the errors your colleagues, and later your pipelines, will hit, and how to read them.

**Why KQL in a foundations module.** Clicking through blades doesn't scale past a dozen resources. Querying does, and the same skill monitors pipelines later.

---

## 8. Expected output

- Resource group `rg-lakehouse-dev-cin` in **Central India** with four tags.
- Budget `budget-lakehouse-monthly` with alerts at 50% and 80% (actual) and 100% (forecasted).
- Two policy assignments on the resource group, both **Deny**.
- A storage account attempt in **East US** is **rejected** by policy at *Review + create*; one without an `env` tag is rejected too.
- The test user sees the resource group but **cannot create** anything in it (`AuthorizationFailed`).
- A compliant, free resource, the managed identity `id-lakehouse-pipelines`, is created successfully (Central India, tagged).
- The three break-fix queries return correct results.
- The Activity log shows your policy and role-assignment operations.

---

## 9. Common errors

| Message | Cause | Fix |
|---|---|---|
| `RequestDisallowedByPolicy` | A policy denied the request (by design in this lab) | Read which policy in the error, then change the request (region, tags) |
| `AuthorizationFailed ... does not have authorization to perform action ...` | The signed-in identity's role doesn't allow it at that scope | Check *Access control (IAM) → Check access*; assign the right role at the right scope |
| Policy doesn't block anything yet | New assignments take up to ~30 minutes | Wait, then retry |
| New role doesn't work yet | Role assignments take up to ~10 minutes | Sign out and in again, or wait |
| Can't create a budget | Your account lacks Cost Management permissions, or the offer type limits it | Use the subscription where you're Owner; check the *Budgets* blade at subscription scope |
| `The subscription is disabled` | Free Trial credit used up or trial expired | Upgrade to pay-as-you-go (spending stays under your control with budgets) |
| KQL: `'where' operator: Failed to resolve column` | Column name wrong or removed by an earlier `project` | Check spelling; filter before you `project` |

---

## 10. Verify the AI

A teammate asked an AI assistant: *"Set up a secure Azure foundation for our data platform."* It answered:

> 1. Create one resource group called `DataPlatform` in **East US** for all environments (dev, test, prod) so everything is in one place.
> 2. Make the whole data team **Owner** of the subscription so nobody gets blocked.
> 3. Create a budget so Azure **automatically shuts down** resources when you reach the limit.
> 4. Tags are inherited from the resource group, so you only need to tag the resource group.
> 5. Assign the *Allowed locations* policy and it will also prevent resource groups from being created in other regions.
> 6. Use the storage account's **access keys** in your pipelines; they never expire, so pipelines won't break.

Find **at least six problems** before opening the answer.

<details>
<summary>Answer (open after trying)</summary>

| # | Problem | Why it matters | Better |
|---|---|---|---|
| 1 | One RG for dev, test and prod | Shared lifecycle and access: deleting or securing one affects all | One RG (often one subscription) per environment |
| 2 | East US for an Indian retailer | Data residency and latency | An Indian region, enforced by policy |
| 3 | Everyone Owner of the subscription | Anyone can delete anything and grant themselves more | Contributor on dev RG; Reader in prod; Owner rare and time-limited |
| 4 | Budgets shut resources down | They don't; they only alert | Budgets + alerts + clean-up; spending limit exists only on trial offers |
| 5 | Tags inherited from the RG | They aren't | Tag resources, or use the *Inherit a tag* (Modify) policy |
| 6 | Allowed locations blocks RGs | It excludes resource groups | Also assign *Allowed locations for resource groups* if needed |
| 7 | Storage access keys in pipelines | Full control of the account, shared secret, leaks are catastrophic | Managed identities + data roles (Module 2) |
| 8 | Name `DataPlatform` | No environment, region or type in the name | A naming standard |

</details>

Add this exercise to your notes (`ai-log.md` in your own fork or notebook).

---

## 11. Practice assignment

**A. Build** (follow the [lab](01-lab-azure-foundations.md))

1. Complete Parts 1–9 of the lab.

**B. Understand**

2. You assigned *Reader* at the resource group. List two things the test user **can** see and two things it **can't** do. What changes if you assign *Reader* at the subscription instead?
3. The *Allowed locations* policy didn't stop you creating the resource group itself in any region. Why, and which policy would?
4. Your budget is ₹1,000. On day 10 you've spent ₹300 and the forecast says ₹1,200. Which of your alerts fire, and which would have fired without the forecast alert?
5. Explain control plane vs data plane with one example each. Why can an Owner of a storage account fail to read a file in it?
6. Deny vs Modify for tags: give one advantage of each.

**C. Break-fix**

7. Fix the three queries in `breakfix/module-01/`. For each, write the error (or wrong result), the cause, and the fix.

**D. Verify the AI**

8. Do section 10.

**E. Senior lens**

9. Kestrel's CFO asks: "Why did Azure cost ₹40,000 last month when the plan was ₹15,000?" Using only what you learned here, list the steps you'd take, in order, to answer within an hour, and one guardrail you'd add so it doesn't happen again.

When finished, reply with your answers to **2–9** and **"Module 1 done"**.

---

## 12. Interview questions

**Beginner**

1. **What is a resource group, and how do you decide what goes in one?** A logical container of resources that share a lifecycle; group by environment and workload; everything deleted together.
2. **Explain Owner, Contributor and Reader.** Owner: everything including access; Contributor: manage resources, no access management; Reader: view only.
3. **What are tags for?** Cost allocation, ownership, automation and clean-up; not inherited by default.

**Mid-level**

4. **How does Azure RBAC decide whether a request is allowed?** It sums the role assignments that apply to the principal at that scope and its parents (and checks deny assignments); allowed if any role permits the action.
5. **RBAC vs Azure Policy?** RBAC controls who can perform actions; Policy controls which resource configurations are allowed, regardless of who asks.
6. **Control plane vs data plane permissions?** Managing the resource vs accessing its contents; different roles; e.g. Contributor vs Storage Blob Data Reader.

**Senior / lead**

7. **Design a subscription and resource-group strategy for dev, test and prod data platforms.** Separate subscriptions (or at least RGs) per environment under a management group; policies and baseline roles at the management group; budgets per subscription; naming and tagging standard; break-glass Owner; access via groups, not individuals; privileged access just-in-time.
8. **A team keeps creating expensive resources in the wrong region. How do you stop it without blocking them?** Policy: Deny on locations and allowed SKUs at the management group; Modify for tags; Audit first to measure impact, then Deny; communicate and document exemptions.
9. **How do you find out who deleted a resource last Tuesday?** Activity log (90 days) filtered by operation and resource; export to Log Analytics for longer retention and alerting.

---

➡️ Next: **Module 2: Identity and secrets** (Entra ID, managed identities, Key Vault)
