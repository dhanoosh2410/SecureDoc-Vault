#!/usr/bin/env bash
set -euo pipefail
mkdir -p ~/.ssh
ssh-keygen -t ed25519 -f ~/.ssh/securedoc-vault -C "securedoc-vault" -N ""
echo "Public key created at ~/.ssh/securedoc-vault.pub"
