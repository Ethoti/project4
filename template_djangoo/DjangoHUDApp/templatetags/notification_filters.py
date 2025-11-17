from django import template

register = template.Library()

@register.filter
def exclude_accepted(notifications):
    # Check if 'status' exists in the dictionary and filter out 'accepted' values
    return [notification for notification in notifications if notification.get('status') != 'accepted']
