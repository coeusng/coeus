#!/usr/bin/env bash
# Update the live COEUS app on Namecheap from GitHub.
# Run ON THE SERVER:  bash ~/coeusng/scripts/deploy_namecheap.sh
set -euo pipefail
cd ~/coeusng
git fetch -q origin main
git reset -q --hard origin/main
cd coeus
source ~/virtualenv/coeusng/coeus/3.14/bin/activate
pip install -q -r requirements.txt
python manage.py migrate --noinput
python manage.py collectstatic --noinput -v 0
python manage.py check --deploy --fail-level ERROR
mkdir -p tmp && touch tmp/restart.txt
echo "Deployed $(git log --oneline -1)"
