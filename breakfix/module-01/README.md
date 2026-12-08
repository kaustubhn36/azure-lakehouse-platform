# Module 1 break-fix: Resource Graph queries

Three KQL queries for **Resource Graph Explorer** (Azure portal). Each one is broken in a way you'll meet in real work.

| File | Symptom |
|---|---|
| `01_missing_tags.kql` | Doesn't run |
| `02_inventory_by_tag.kql` | Runs, returns nothing |
| `03_policy_assignments.kql` | Doesn't run |

How to work:

1. Paste the query into Resource Graph Explorer and press **Run query**.
2. Write down the exact error (or the wrong result).
3. Find the cause **before** looking at the answer key in [Lab Part 8](../../docs/01-lab-azure-foundations.md#part-8-resource-graph-explorer-and-the-break-fix-queries).
4. Fix it, run it, and keep your fixed version in your notes.

Don't change these files in the repository: they're meant to stay broken for the next learner.
