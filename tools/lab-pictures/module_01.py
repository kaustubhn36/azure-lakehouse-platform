"""Module 1 lab pictures. Rendered by render.py into docs/images/module-01/."""

from render import portal

IMAGES = {}


def form(rows):
    return "".join(f'<div class="field"><span class="l">{k}</span>{v}</div>' for k, v in rows)


def box(text, hl=False):
    return f'<span class="input{" hl" if hl else ""}">{text}</span>'


def m(n):
    return f'<span class="m">{n}</span>'


def tabs(names, active):
    return '<div style="margin-bottom:12px">' + "".join(
        f'<span class="tag" style="background:#e8f1fb"><b>{t}</b></span>' if t == active else f'<span class="tag">{t}</span>'
        for t in names) + "</div>"


IMAGES["01-subscription-overview"] = portal(
 "Home › Subscriptions › Azure subscription 1", "Azure subscription 1 | Overview",
 '''<div class="cols"><div class="nav"><div class="on">Overview</div><div>Activity log</div><div>Access control (IAM)</div><div>Tags</div>
 <div class="grp">Cost Management</div><div>Cost analysis</div><div>Budgets</div><div class="grp">Settings</div><div>Resource groups</div><div>Resources</div></div>
 <div class="main"><table style="width:auto">
 <tr><td><b>Subscription ID</b></td><td>xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx 🔒</td></tr>
 <tr><td><b>Offer</b>''' + m(1) + '''</td><td class="hl">Free Trial (or Pay-As-You-Go)</td></tr>
 <tr><td><b>Status</b></td><td>Active</td></tr>
 <tr><td><b>My role</b>''' + m(2) + '''</td><td class="hl">Owner</td></tr></table>
 <div class="note"><b>Access control (IAM) → Check access → View my access</b> shows the same: Owner at subscription scope.<br>
 Old resource groups or budgets from earlier experiments? Delete them now''' + m(3) + '''.</div></div></div>''',
 "1 Offer: trial or pay-as-you-go · 2 You need Owner · 3 Clean up old experiments first")

IMAGES["02-create-rg"] = portal(
 "Home › Resource groups › Create a resource group", "Create a resource group",
 tabs(["Basics", "Tags", "Review + create"], "Tags")
 + '''<table style="width:900px"><tr><th>Name</th><th>Value</th></tr>
 <tr><td>project</td><td>lakehouse</td></tr><tr class="hl"><td>env</td><td>dev</td></tr>
 <tr><td>owner</td><td>kn</td></tr><tr><td>costcenter</td><td>learning</td></tr></table>''' + m(2)
 + '<div class="note">Basics tab: Resource group <b>rg-lakehouse-dev-cin</b>' + m(1) + ' · Region <b>(Asia Pacific) Central India</b>.<br>'
 'Tag values are case-sensitive: always lowercase <b>dev</b>.</div>'
 '<div style="margin-top:14px"><span class="btn">Review + create</span>' + m(3) + '</div>',
 "1 Name and region on Basics · 2 Four tags, lowercase values · 3 Review + create, then Create")

IMAGES["03-budget"] = portal(
 "Home › Cost Management › Budgets › Create budget", "Create budget",
 tabs(["Create a budget", "Set alerts"], "Set alerts")
 + '''<table style="width:1000px"><tr><th>Type</th><th>% of budget</th><th>Amount</th><th>Action group</th></tr>
 <tr><td>Actual</td><td>50</td><td>₹500</td><td>None</td></tr>
 <tr><td>Actual</td><td>80</td><td>₹800</td><td>None</td></tr>
 <tr class="hl"><td>Forecasted</td><td>100</td><td>₹1,000</td><td>None</td></tr></table>''' + m(2)
 + form([("Alert recipients (email)", box("you@example.com", True) + m(3))])
 + '<div class="note">Previous tab: name <b>budget-lakehouse-monthly</b>, Monthly, amount <b>1000</b>' + m(1) + '.<br>'
 'A budget only <b>emails</b>. It never stops or deletes resources.</div>',
 "1 ₹1,000 monthly · 2 Two actual alerts + one forecast alert · 3 Your email")

IMAGES["04-assign-policy"] = portal(
 "Home › Policy › Assignments › Assign policy", "Assign policy",
 tabs(["Basics", "Parameters", "Remediation", "Non-compliance messages", "Review + create"], "Basics")
 + form([("Scope", box("Azure subscription 1/rg-lakehouse-dev-cin", True) + m(1)),
         ("Policy definition", box("Allowed locations  (Built-in)", True) + m(2)),
         ("Assignment name", box("Allowed locations - lakehouse dev")),
         ("Policy enforcement", '<span class="dot on"></span>&nbsp;Enabled&nbsp;&nbsp;<span class="dot"></span>&nbsp;Disabled')])
 + '<div class="note">Parameters tab → Allowed locations: <b>Central India</b> only' + m(3) + '.<br>'
 'Then a second assignment: <b>Require a tag on resources</b>, Tag Name <b>env</b>.<br>'
 'Enforcement starts within about 30 minutes.</div>',
 "1 Scope: the resource group · 2 Built-in definition · 3 Central India only")

IMAGES["05-new-user"] = portal(
 "Home › Microsoft Entra ID › Users › New user", "Create new user",
 tabs(["Basics", "Properties", "Assignments", "Review + create"], "Basics")
 + form([("User principal name", box("de.reader", True) + " @ " + box("yourname.onmicrosoft.com") + m(1)),
         ("Display name", box("DE Reader (test)")),
         ("Password", '<span class="chk">✓</span>&nbsp;Auto-generate password&nbsp;&nbsp;' + box("••••••••••••", True) + m(2)),
         ("Account enabled", '<span class="chk">✓</span>')])
 + '<div class="note">🔒 Copy the generated password now: it is shown only once. The user must change it at first sign-in.</div>'
 '<div style="margin-top:14px"><span class="btn">Review + create</span>' + m(3) + '</div>',
 "1 A test identity in your directory · 2 Copy the password once · 3 Create")

IMAGES["06-role-assignment"] = portal(
 "Home › rg-lakehouse-dev-cin › Access control (IAM)", "rg-lakehouse-dev-cin | Access control (IAM)",
 tabs(["Check access", "Role assignments", "Roles", "Deny assignments"], "Role assignments")
 + '''<table style="width:1100px"><tr><th>Name</th><th>Type</th><th>Role</th><th>Scope</th></tr>
 <tr class="hl"><td>DE Reader (test)</td><td>User</td><td>Reader</td><td>This resource</td></tr>
 <tr><td>You</td><td>User</td><td>Owner</td><td>Subscription (Inherited)</td></tr></table>''' + m(2)
 + '<div class="note">+ Add → Add role assignment → Role: <b>Reader</b> → Members: <b>DE Reader (test)</b> → Review + assign' + m(1) + '.<br>'
 'Your Owner role is <b>inherited</b> from the subscription' + m(3) + ': nothing needed here.</div>',
 "1 Add a role assignment · 2 Reader at this scope only · 3 Inheritance from the subscription")

IMAGES["07-authorization-failed"] = portal(
 "Home › Storage accounts › Create (signed in as de.reader)", "Create a storage account",
 '''<div class="dlg" style="width:1150px;border-color:#d13438"><b style="color:#d13438">✖ Validation failed.</b>''' + m(1) + '''
 <div style="font-family:monospace;font-size:15px;margin-top:12px;line-height:1.6">
 {"code": "<b>AuthorizationFailed</b>",<br>
 &nbsp;"message": "The client '<span class="hl">de.reader@yourname.onmicrosoft.com</span>' with object id '…' does not have<br>
 &nbsp;authorization to perform action '<span class="hl">Microsoft.Resources/deployments/validate/action</span>'<br>
 &nbsp;over scope '<span class="hl">/subscriptions/…/resourceGroups/rg-lakehouse-dev-cin</span>/…' or the scope is invalid."}</div></div>'''
 + '<div class="note">Who' + m(2) + ' · what action' + m(3) + ' · where' + m(4) + '. Reader allows only <b>*/read</b>, so this is the expected result.</div>',
 "1 Validation fails · 2 Who · 3 Which permission is missing · 4 At which scope")

IMAGES["08-policy-denied"] = portal(
 "Home › Storage accounts › Create", "Create a storage account",
 '''<div class="dlg" style="width:1150px;border-color:#d13438"><b style="color:#d13438">✖ Validation failed. View error details</b>''' + m(1) + '''
 <div style="font-family:monospace;font-size:15px;margin-top:12px;line-height:1.6">
 "code": "<b class="hl">RequestDisallowedByPolicy</b>",''' + m(2) + '''<br>
 "message": "Resource 'stregiontestkn' was disallowed by policy.<br>
 &nbsp;Reasons: 'Lakehouse resources must be in Central India (data residency).'"<br>
 "policyAssignmentDisplayName": "<span class="hl">Allowed locations - lakehouse dev</span>"''' + m(3) + '''</div></div>
 <div class="note">You are Owner, and it still fails: <b>policy applies to everyone</b>. Nothing was created, so nothing is billed.<br>
 Then try Central India <b>without</b> the env tag: denied by <b>Require env tag - lakehouse dev</b>.</div>''',
 "1 Validation fails before anything is created · 2 The policy error code · 3 Which assignment, and your message")

IMAGES["09-resource-graph"] = portal(
 "Home › Resource Graph Explorer", "Resource Graph Explorer",
 '''<div style="background:#f7f7f7;border:1px solid #c8c8c8;border-radius:4px;padding:12px 16px;font-family:monospace;font-size:16px;line-height:1.6;width:1000px" class="hl">
 resources<br>| where resourceGroup =~ "rg-lakehouse-dev-cin"<br>| project name, type, location, tags</div>''' + m(1)
 + '<div style="margin:12px 0"><span class="btn">▷ Run query</span>' + m(2) + '</div>'
 + '''<table style="width:1150px"><tr><th>name</th><th>type</th><th>location</th><th>tags</th></tr>
 <tr><td>id-lakehouse-pipelines</td><td>microsoft.managedidentity/userassignedidentities</td><td>centralindia</td>
 <td>{"project":"lakehouse","env":"dev","owner":"kn","costcenter":"learning"}</td></tr></table>''' + m(3)
 + '<div class="note">KQL: a table, then <b>|</b> before each step. <b>==</b> is case-sensitive, <b>=~</b> is not.</div>',
 "1 Your query · 2 Run · 3 One compliant resource with all four tags")
