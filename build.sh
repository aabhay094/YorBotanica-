#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate --no-input

python manage.py shell -c "
from django.contrib.auth.models import User
from django.core.management import call_command
import os

if User.objects.count() == 0 and os.path.exists('initial_data.json'):
    print('Loading initial database snapshot...')
    call_command('loaddata', 'initial_data.json')
    print('Database loaded successfully!')
else:
    print('Database already populated — skipping loaddata to protect live data.')
"
