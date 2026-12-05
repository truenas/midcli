# -*- coding=utf-8 -*-
import logging

from prompt_toolkit.application.current import get_app
from prompt_toolkit.filters import Condition
from prompt_toolkit.key_binding.bindings.focus import focus_next, focus_previous
from prompt_toolkit.key_binding.key_bindings import KeyBindings, merge_key_bindings
from prompt_toolkit.widgets import CheckboxList as _CheckboxList, RadioList as _RadioList

from midcli.utils.lang import undefined

__all__ = [
    "RadioList",
    "CheckboxList",
]

logger = logging.getLogger(__name__)


class _DialogListMixin:
    """
    Changes to the prompt_toolkit lists that midcli needs.

    Up on the first item and Down on the last item move the focus out of the list. All parts of a row use the style of
    the row, so the label of the selected row is highlighted too.
    """

    def _add_key_bindings(self, kb):
        kb.add("up", filter=Condition(lambda: self._selected_index == 0))(focus_previous)
        kb.add("down", filter=Condition(lambda: self._selected_index == len(self.values) - 1))(focus_next)
        self.control.key_bindings = merge_key_bindings([self.control.key_bindings, kb])

    def _get_text_fragments(self):
        result = []
        row = 0
        for style, text, *mouse_handler in super()._get_text_fragments():
            if text == "\n":
                row += 1
            elif style != "[SetCursorPosition]":
                style = self._row_style(row)

            result.append((style, text, *mouse_handler))

        return result

    def _row_style(self, row):
        value = self.values[row][0]
        if self.multiple_selection:
            checked = value in self.current_values
        else:
            checked = value == self.current_value

        style = ""
        if checked:
            style += " " + self.checked_style
        if row == self._selected_index:
            style += " " + self.selected_style

        return style or self.default_style


class RadioList(_DialogListMixin, _RadioList):
    """
    List of radio buttons. No item is checked when there is no current value. Enter and Space check the item under the
    cursor and close the dialog with that value.
    """

    def __init__(self, values, current_value=undefined):
        super().__init__(values)

        self.current_value = undefined
        if current_value is not undefined:
            self._selected_index = [value for value, _ in values].index(current_value)
            self.current_value = current_value

        kb = KeyBindings()

        @kb.add("enter")
        @kb.add(" ")
        def _submit(event):
            self._handle_enter()
            get_app().exit(result=self.current_value)

        self._add_key_bindings(kb)


class CheckboxList(_DialogListMixin, _CheckboxList):
    """
    List of checkbox buttons. The checked items keep the order of `values`.
    """

    def __init__(self, values, current_values=undefined):
        super().__init__(values)

        if current_values is not undefined:
            indexes = [i for i, (value, _) in enumerate(values) if value in current_values]
            if indexes:
                self._selected_index = indexes[0]
                self.current_values = [values[i][0] for i in indexes]

        self._add_key_bindings(KeyBindings())
