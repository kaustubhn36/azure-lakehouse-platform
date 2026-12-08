"""Module 2 lab pictures. Rendered by render.py into docs/images/module-02/."""

from render import portal, terminal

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


IMAGES["01-new-group"] = portal(
 "Home › Microsoft Entra ID › Groups › New group", "New Group",
 form([("Group type", box("Security")),
       ("Group name", box("grp-lakehouse-dev-readers", True) + m(1)),
       ("Group description", box("Read-only access to the lakehouse dev environment")),
       ("Membership type", box("Assigned")),
       ("Owners", box("You")),
       ("Members", box("DE Reader (test)", True) + m(2))])
 + '<div class="note">Then on <b>rg-lakehouse-dev-cin → Access control (IAM)</b>: assign <b>Reader</b> to the <b>group</b>, '
   'and delete the direct <i>DE Reader (test) · Reader</i> assignment' + m(3) + '.</div>',
 "1 A security group · 2 de.reader as member · 3 Roles go to the group, not the person")

IMAGES["02-create-kv"] = portal(
 "Home › Key vaults › Create a key vault", "Create a key vault",
 tabs(["Basics", "Access configuration", "Networking", "Tags", "Review + create"], "Basics")
 + form([("Resource group", box("rg-lakehouse-dev-cin")),
         ("Key vault name", box("kv-lakehouse-dev-kn", True) + m(1)),
         ("Region", box("Central India")),
         ("Pricing tier", box("Standard")),
         ("Days to retain deleted vaults", box("7")),
         ("Purge protection", '<span class="dot on"></span>&nbsp;Disable&nbsp;&nbsp;<span class="dot"></span>&nbsp;Enable' + m(2))])
 + '<div class="note">Access configuration tab: <b>Azure role-based access control (recommended)</b>' + m(3) + '.<br>'
   'Tags: project, <b>env=dev</b>, owner, costcenter (the Module 1 policy requires env).</div>',
 "1 Globally unique name · 2 Off for learning, on in production · 3 RBAC permission model")

IMAGES["03-not-allowed-by-rbac"] = portal(
 "Home › kv-lakehouse-dev-kn › Secrets", "kv-lakehouse-dev-kn | Secrets",
 '''<div class="cols"><div class="nav"><div>Overview</div><div>Access control (IAM)</div><div class="grp">Objects</div><div>Keys</div><div class="on">Secrets</div><div>Certificates</div></div>
 <div class="main"><div class="dlg hl" style="width:860px;margin:6px 0;border-color:#d13438">
 <b style="color:#d13438">The operation is not allowed by RBAC.</b>''' + m(1) + '''<br>
 If role assignments were recently changed, please wait several minutes for role assignments to become effective.</div>
 <div class="note">You are <b>Owner</b> (control plane) and created the vault, but reading secrets is <b>data plane</b>''' + m(2) + '''.<br>
 With the RBAC model, nobody gets data access automatically: assign <b>Key Vault Secrets Officer</b> to yourself''' + m(3) + '''.</div></div></div>''',
 "1 Expected failure · 2 Owner ≠ data access · 3 The fix: a data-plane role")

IMAGES["04-secrets-officer"] = portal(
 "Home › kv-lakehouse-dev-kn › Access control (IAM) › Add role assignment", "Add role assignment",
 tabs(["Role", "Members", "Review + assign"], "Role")
 + '''<table style="width:1100px"><tr><th>Name</th><th>Description</th></tr>
 <tr><td>Key Vault Administrator</td><td>All data-plane operations on secrets, keys, certificates</td></tr>
 <tr class="hl"><td><b>Key Vault Secrets Officer</b></td><td>Create, update, delete and read secrets</td></tr>
 <tr><td>Key Vault Secrets User</td><td>Read secret contents</td></tr>
 <tr><td>Key Vault Reader</td><td>Read metadata only; can't read secret values</td></tr></table>''' + m(1)
 + '<div class="note">Members: <b>you</b>' + m(2) + '. Later: <b>Secrets User</b> for id-lakehouse-pipelines (managed identity)' + m(3) + ', '
   '<b>Key Vault Reader</b> for grp-lakehouse-dev-readers.</div>',
 "1 Secrets Officer for you · 2 Yourself as member · 3 Least privilege for pipelines: Secrets User")

IMAGES["05-secret-versions"] = portal(
 "Home › kv-lakehouse-dev-kn › Secrets › demo-api-key", "demo-api-key | Versions",
 '<div style="margin-bottom:12px"><span class="btn2">+ New Version</span>' + m(1) + ' <span class="btn2">Delete</span></div>'
 + '''<table style="width:1150px"><tr><th>Version</th><th>Status</th><th>Activation date</th><th>Expiration date</th></tr>
 <tr><td>CURRENT VERSION<br>8f2c…e41a</td><td>✅ Enabled</td><td>—</td><td>one year from today</td></tr>
 <tr class="hl"><td>OLDER VERSIONS<br>1b7d…09c3</td><td>⛔ Disabled</td><td>—</td><td>one year from today</td></tr></table>''' + m(2)
 + '<div class="note">Readers that ask for the secret <b>without a version</b> always get the current one' + m(3) + ': '
   'rotation = create a new version, no code change.<br>Content type: <i>Fake API key for Module 2</i>.</div>',
 "1 New version = rotation · 2 Old version disabled · 3 No version in the request = always the latest")

IMAGES["06-secret-scope"] = portal(
 "Home › kv-lakehouse-dev-kn › Secrets › demo-api-key › Access control (IAM)", "demo-api-key | Access control (IAM)",
 tabs(["Check access", "Role assignments", "Roles"], "Role assignments")
 + '''<table style="width:1150px"><tr><th>Name</th><th>Role</th><th>Scope</th></tr>
 <tr class="hl"><td>DE Reader (test)</td><td>Key Vault Secrets User</td><td><b>This resource</b> (the secret)</td></tr>
 <tr><td>grp-lakehouse-dev-readers</td><td>Key Vault Reader</td><td>kv-lakehouse-dev-kn (Inherited)</td></tr>
 <tr><td>id-lakehouse-pipelines</td><td>Key Vault Secrets User</td><td>kv-lakehouse-dev-kn (Inherited)</td></tr>
 <tr><td>You</td><td>Key Vault Secrets Officer</td><td>kv-lakehouse-dev-kn (Inherited)</td></tr></table>''' + m(1)
 + '<div class="note">As de.reader: both secret <b>names</b> visible' + m(2) + ', value of <b>demo-api-key</b> only' + m(3) + '.</div>',
 "1 Secret-level scope · 2 Names via Key Vault Reader (group) · 3 One value via Secrets User")

IMAGES["07-recover-secret"] = portal(
 "Home › kv-lakehouse-dev-kn › Secrets › Manage deleted secrets", "Deleted secrets",
 '''<table style="width:1100px"><tr><th></th><th>Name</th><th>Deleted date</th><th>Scheduled purge date</th></tr>
 <tr class="hl"><td><span class="chk">✓</span></td><td>demo-other-secret</td><td>today</td><td>in 7 days</td></tr></table>''' + m(1)
 + '<div style="margin-top:14px"><span class="btn">Recover</span>' + m(2) + ' <span class="btn2">Purge</span>' + m(3) + '</div>'
 + '<div class="note">Soft delete is always on: recoverable for the retention period (7 days for this vault).<br>'
   '<b>Purge</b> deletes forever. With purge protection on, purge is refused until the retention period ends.</div>',
 "1 The deleted secret · 2 Recover it · 3 Purge only works because purge protection is off")

IMAGES["08-python-breakfix"] = terminal("Windows PowerShell (laptop)",
 '<span class="c">PS C:\\Projects\\azure-lakehouse-platform&gt;</span> python my_read_secret.py\n'
 + '<span class="d"># a browser opens: sign in as yourself</span>\n'
 + '<span class="r">azure.core.exceptions.ServiceRequestError: &lt;urllib3...&gt;: Failed to resolve\n'
 + "'kv-lakehouse-dev-kn.vault.azure.com'</span>   <span class=\"r\">← 1 bug 1</span>\n"
 + '<span class="d"># ...fix, rerun...</span>\n'
 + '<span class="r">azure.core.exceptions.HttpResponseError: (BadParameter) ... secret name ...</span>   <span class="r">← 2 bug 2</span>\n'
 + '<span class="d"># ...fix, rerun...</span>\n'
 + 'Secret : demo-api-key\n'
 + 'Value  : <span class="r">demo-value-v2</span>   <span class="r">← 3 bug 3: it "works", and that is the problem</span>\n'
 + 'Version: 8f2c…e41a\n'
 + '<span class="d"># fixed: name, version, Length: 13, Updated: ...  (never the value)</span>\n',
 "1 Wrong DNS suffix · 2 Invalid secret name · 3 A secret printed to the console")
