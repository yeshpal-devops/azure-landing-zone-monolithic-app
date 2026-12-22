#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
(cd secure-software-supply-chain && python3 -m unittest -v)
(cd aks-gitops-platform && python3 validate.py -v)
(cd sre-observability && python3 -m unittest -v)
(cd internal-developer-platform && python3 -m unittest -v)
