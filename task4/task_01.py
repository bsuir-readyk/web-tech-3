"""Task 01 - FormBuilder class.

Builds HTML forms programmatically with text fields and radio groups.
"""

from html import escape


class FormBuilder:
    """Builds an HTML form with text fields and radio button groups."""

    def __init__(self, method: str = "GET", action: str = "/", submit_text: str = "Submit"):
        self.method = method.upper()
        self.action = action
        self.submit_text = submit_text
        self._fields: list[str] = []

    def add_text_field(self, name: str, default_value: str = "") -> "FormBuilder":
        """Add a text input field to the form."""
        field_html = (
            f'<div class="form-field">'
            f'<label for="{escape(name)}">{escape(name)}</label>'
            f'<input type="text" id="{escape(name)}" name="{escape(name)}" '
            f'value="{escape(default_value)}">'
            f'</div>'
        )
        self._fields.append(field_html)
        return self

    def add_radio_group(self, name: str, options: list[str]) -> "FormBuilder":
        """Add a radio button group to the form."""
        radios = ""
        for option in options:
            radios += (
                f'<label>'
                f'<input type="radio" name="{escape(name)}" value="{escape(option)}">'
                f' {escape(option)}'
                f'</label> '
            )
        field_html = (
            f'<div class="form-field">'
            f'<span class="group-label">{escape(name)}</span>'
            f'<div class="radio-group">{radios}</div>'
            f'</div>'
        )
        self._fields.append(field_html)
        return self

    def get_form(self) -> str:
        """Return the complete HTML form string."""
        fields_html = "\n".join(self._fields)
        return (
            f'<form method="{escape(self.method)}" action="{escape(self.action)}">\n'
            f'{fields_html}\n'
            f'<button type="submit">{escape(self.submit_text)}</button>\n'
            f'</form>'
        )


def demo() -> str:
    """Build a demo form and return HTML."""
    builder = FormBuilder(method="POST", action="/submit", submit_text="Send")
    builder.add_text_field("username", "guest")
    builder.add_text_field("email")
    builder.add_radio_group("role", ["Admin", "User", "Guest"])
    builder.add_radio_group("newsletter", ["Yes", "No"])
    return builder.get_form()


if __name__ == "__main__":
    print(demo())
