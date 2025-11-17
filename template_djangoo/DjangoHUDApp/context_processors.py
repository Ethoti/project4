def global_user_name(request):
    """Add the user's name to the context if available in the session."""
    name = request.session.get('username', 'Guest')  # Default to 'Guest' if no username is found
    email = request.session.get('email', 'no email available')
    return {'name': name,'email':email}

import os
import json
from django.conf import settings

# Define the global path for the notifications file
NOTIFICATIONS_FILE_PATH = os.path.join(settings.BASE_DIR, 'DjangoHUDApp', 'notifications.json')

def get_notifications(request):
    """Load notifications from the JSON file."""
    if os.path.exists(NOTIFICATIONS_FILE_PATH):
        try:
            with open(NOTIFICATIONS_FILE_PATH, 'r') as file:
                return {'notifications': json.load(file)}
        except (json.JSONDecodeError, IOError):
            # If file is corrupted or cannot be read, return an empty list
            return {'notifications': []}
    return {'notifications': []}



