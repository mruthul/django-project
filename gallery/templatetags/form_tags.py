from django import template

register = template.Library()


@register.filter
def bootstrap(field):
    """Render a bound form field with the matching Bootstrap class."""
    widget = field.field.widget
    if getattr(widget, "input_type", "") == "select" or widget.__class__.__name__.endswith("Select"):
        css = "form-select"
    else:
        css = "form-control"
    if field.errors:
        css += " is-invalid"
    existing = widget.attrs.get("class", "")
    return field.as_widget(attrs={"class": f"{existing} {css}".strip()})
