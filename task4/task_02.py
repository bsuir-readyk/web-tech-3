"""Task 02 - SafeFormBuilder class.

Inherits FormBuilder and pre-fills form values from query parameters.
"""

from html import escape

from task_01 import FormBuilder


class SafeFormBuilder(FormBuilder):
    """A FormBuilder that pre-fills values from request parameters."""

    def __init__(
        self,
        method: str = "GET",
        action: str = "/",
        submit_text: str = "Submit",
        params: dict[str, str] | None = None,
    ):
        super().__init__(method, action, submit_text)
        self._params = params or {}

    def add_text_field(self, name: str, default_value: str = "") -> "SafeFormBuilder":
        """Add a text field, pre-filled from params if available."""
        value = self._params.get(name, default_value)
        return super().add_text_field(name, value)

    def add_radio_group(self, name: str, options: list[str]) -> "SafeFormBuilder":
        """Add a radio group with the matching option pre-selected from params."""
        selected = self._params.get(name)
        radios = ""
        for option in options:
            checked = " checked" if option == selected else ""
            radios += (
                f'<label>'
                f'<input type="radio" name="{escape(name)}" '
                f'value="{escape(option)}"{checked}>'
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
        """Return the complete HTML form."""
        return super().get_form()


def demo(params: dict[str, str] | None = None) -> str:
    """Build a demo form with optional pre-filled params."""
    builder = SafeFormBuilder(
        method="GET",
        action="/task2",
        submit_text="Send",
        params=params or {},
    )
    builder.add_text_field("someName", "default")
    builder.add_text_field("email", "")
    builder.add_radio_group("role", ["Admin", "User", "Guest"])
    return builder.get_form()


if __name__ == "__main__":
    import sys

    test_params = {}
    for arg in sys.argv[1:]:
        if "=" in arg:
            k, v = arg.split("=", 1)
            test_params[k] = v
    print(demo(test_params))
