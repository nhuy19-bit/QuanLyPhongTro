from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from django import template

register = template.Library()

@register.filter
def tien_vnd(value):
    try:
        amount = Decimal(str(value))
        if not amount.is_finite():
            return ""
        return format(amount.quantize(Decimal("1"), rounding=ROUND_HALF_UP), ",.0f")
    except (InvalidOperation, ValueError, TypeError):
        return ""
