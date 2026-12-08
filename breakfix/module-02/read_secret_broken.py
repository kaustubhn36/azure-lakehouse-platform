"""
Module 2 break-fix: read a Key Vault secret from your laptop, signed in as YOU.

Setup (once, in a terminal on your laptop):
    pip install azure-identity azure-keyvault-secrets
Then set two environment variables (PowerShell):
    $env:KV_NAME = "kv-lakehouse-dev-<your initials>"
    $env:AZURE_TENANT_ID = "<Directory (tenant) ID from Microsoft Entra ID > Overview>"
Run:
    python read_secret_broken.py

A browser window opens for you to sign in. This script has THREE bugs:
two make it fail with an error, one "works" but is a security problem.
Find and fix all three before opening the answer key in Lab Part 8.
"""
import os

from azure.identity import InteractiveBrowserCredential
from azure.keyvault.secrets import SecretClient

VAULT_NAME = os.environ["KV_NAME"]
TENANT_ID = os.environ["AZURE_TENANT_ID"]
SECRET_NAME = "demo_api_key"

credential = InteractiveBrowserCredential(tenant_id=TENANT_ID)
client = SecretClient(vault_url=f"https://{VAULT_NAME}.vault.azure.com", credential=credential)

secret = client.get_secret(SECRET_NAME)
print("Secret :", secret.name)
print("Value  :", secret.value)
print("Version:", secret.properties.version)
