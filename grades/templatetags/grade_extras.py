from django import template

register = template.Library()

@register.filter(name='dict_get')
def dict_get(dictionary, key):
    """Get an item from a dictionary"""
    if dictionary and key:
        return dictionary.get(key)
    return None
