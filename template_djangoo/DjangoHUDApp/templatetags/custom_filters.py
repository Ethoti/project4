import hashlib
from django import template

register = template.Library()

@register.filter
def gravatar_url(email, size=60):
    """
    Generate the Gravatar URL for a given email.
    :param email: User's email address.
    :param size: Size of the avatar image (default: 60px).
    :return: Gravatar URL.
    """
    email_hash = hashlib.md5(email.strip().lower().encode('utf-8')).hexdigest()
    return f"https://www.gravatar.com/avatar/{email_hash}?s={size}&d=identicon"


from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """Fetches the value from a dictionary using a key."""
    return dictionary.get(key, '')  # Default to an empty string if the key doesn't exist


from django import template

register = template.Library()

@register.filter
def reject(queryset, value):
    """Filter out items where the specified value is present."""
    return [item for item in queryset if item.status != value]


# DjangoHUDApp/templatetags/custom_filters.py
from django import template

register = template.Library()

@register.filter
def strip(value):
    """Removes leading and trailing whitespace from the string."""
    return value.strip() if isinstance(value, str) else value

from django import template

register = template.Library()

@register.filter
def replace_underscore(value):
    """ Replaces underscores with spaces and capitalizes words """
    return value.replace("_", " ").title()

