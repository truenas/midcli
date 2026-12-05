# -*- coding=utf-8 -*-
import logging

from prompt_toolkit.utils import get_cwidth

from midcli.utils.lang import undefined

from .base_table import TableDisplayModeBase
from .text_mixin import TextMixin

logger = logging.getLogger(__name__)

__all__ = ["TableDisplayMode"]


def render_table(rows, header=None, align=None):
    """Draw rows as an ASCII table in the default PrettyTable style."""
    table = ([header] if header else []) + rows
    table = [[str(cell).split("\n") for cell in row] for row in table]
    widths = [max(get_cwidth(line) for row in table for line in row[i]) for i in range(len(table[0]))]
    align = align or ["l"] * len(widths)
    border = "+" + "+".join("-" * (w + 2) for w in widths) + "+"

    def draw(row):
        lines = []
        for i in range(max(len(cell) for cell in row)):
            parts = []
            for cell, width, a in zip(row, widths, align):
                text = cell[i] if i < len(cell) else ""
                space = " " * (width - get_cwidth(text))
                parts.append(f" {space + text if a == 'r' else text + space} ")
            lines.append("|" + "|".join(parts) + "|")
        return lines

    out = [border]
    if header:
        out += draw(table.pop(0)) + [border]
    for row in table:
        out += draw(row)
    return "\n".join(out + [border])


class TableDisplayMode(TableDisplayModeBase, TextMixin):
    def display_object(self, object):
        if not object:
            return self.display_empty_object()

        return render_table([[k, self.value_to_text(v)] for k, v in object.items()], align=["r", "l"])

    def display_table(self, header, objects):
        table = [
            [
                self.value_to_text(object.get(k, undefined))
                for k in header
            ]
            for object in objects
        ]
        return render_table(table, header)

    def display_empty_list(self):
        return "(empty list)"

    def display_empty_object(self):
        return "(empty object)"

    def display_empty_header(self, count):
        return f"(none of the specified fields found among {count} object(s))"

    def value_to_text(self, value):
        text = self._value_to_readable_text(value)

        if text is not undefined:
            lines = []
            for line in text.split("\n"):
                if len(line) > 64:
                    line = f"{line[:61]}..."
                lines.append(line)

            return "\n".join(lines)

        return f"<{type(value).__name__}>"
