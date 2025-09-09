from django import template

register = template.Library()

@register.filter
def multiply(value, arg):
    """Multiply two numbers (used in cart template)."""
    return value * arg
