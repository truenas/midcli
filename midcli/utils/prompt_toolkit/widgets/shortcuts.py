# -*- coding=utf-8 -*-
import logging

from prompt_toolkit.application import Application
from prompt_toolkit.application.current import get_app
from prompt_toolkit.key_binding.bindings.focus import focus_next, focus_previous
from prompt_toolkit.key_binding.defaults import load_key_bindings
from prompt_toolkit.key_binding.key_bindings import KeyBindings, merge_key_bindings
from prompt_toolkit.layout import Layout
from prompt_toolkit.layout.containers import HSplit
from prompt_toolkit.layout.dimension import Dimension as D
from prompt_toolkit.shortcuts.dialogs import _return_none
from prompt_toolkit.widgets import Button, Dialog, Label, TextArea, ValidationToolbar

from midcli.utils.lang import undefined

from .base import CheckboxList, RadioList

logger = logging.getLogger(__name__)

__all__ = ["yes_no_dialog", "input_dialog", "radiolist_dialog", "checkboxlist_dialog"]


def yes_no_dialog(title="", text="", yes_text="Yes", no_text="No", style=None):
    """
    Display a Yes/No dialog. The buttons are as wide as their text.
    Return a boolean.
    """
    dialog = Dialog(
        title=title,
        body=Label(text=text, dont_extend_height=True),
        buttons=[
            Button(text=yes_text, handler=lambda: get_app().exit(result=True), width=len(yes_text) + 2),
            Button(text=no_text, handler=lambda: get_app().exit(result=False), width=len(no_text) + 2),
        ],
        with_background=True,
    )

    return _create_app(dialog, style)


def input_dialog(title="", text="", ok_text="OK", cancel_text="Cancel", completer=None, validator=None,
                 password=False, style=None, value=""):
    """
    Display a text input box. OK accepts the text only if it is valid.
    Return the given text, or None when cancelled.
    """

    def accept(buf):
        get_app().layout.focus(ok_button)
        return True  # Keep text.

    def ok_handler():
        if textfield.buffer.validate():
            get_app().exit(result=textfield.text)
        else:
            get_app().layout.focus(textfield)

    ok_button = Button(text=ok_text, handler=ok_handler)

    textfield = TextArea(
        text=value,
        multiline=False,
        password=password,
        completer=completer,
        validator=validator,
        accept_handler=accept,
    )

    dialog = Dialog(
        title=title,
        body=HSplit(
            [
                Label(text=text, dont_extend_height=True),
                textfield,
                ValidationToolbar(),
            ],
            padding=D(preferred=1, max=1),
        ),
        buttons=[ok_button, Button(text=cancel_text, handler=_return_none)],
        with_background=True,
    )

    return _create_app(dialog, style)


def radiolist_dialog(title="", text="", ok_text="Ok", cancel_text="Cancel", values=None, style=None,
                     current_value=undefined):
    """
    Display a list of items. The user can choose one item.
    Return the chosen value, or None when cancelled.
    """
    radio_list = RadioList(values or [], current_value)
    return _list_dialog(title, text, ok_text, cancel_text, radio_list, lambda: radio_list.current_value, style)


def checkboxlist_dialog(title="", text="", ok_text="Ok", cancel_text="Cancel", values=None, style=None,
                        current_values=undefined):
    """
    Display a list of items. The user can choose many items.
    Return the list of chosen values, or None when cancelled.
    """
    cb_list = CheckboxList(values or [], current_values)
    return _list_dialog(title, text, ok_text, cancel_text, cb_list, lambda: cb_list.current_values, style)


def _list_dialog(title, text, ok_text, cancel_text, dialog_list, get_result, style):
    dialog = Dialog(
        title=title,
        body=HSplit(
            [Label(text=text, dont_extend_height=True), dialog_list],
            padding=1,
        ),
        buttons=[
            Button(text=ok_text, handler=lambda: get_app().exit(result=get_result())),
            Button(text=cancel_text, handler=_return_none),
        ],
        with_background=True,
    )

    return _create_app(dialog, style)


def _create_app(dialog, style):
    # Tab and Up/Down move the focus between the parts of the dialog.
    bindings = KeyBindings()
    bindings.add("tab")(focus_next)
    bindings.add("s-tab")(focus_previous)
    bindings.add("down")(focus_next)
    bindings.add("up")(focus_previous)

    return Application(
        layout=Layout(dialog),
        key_bindings=merge_key_bindings([load_key_bindings(), bindings]),
        mouse_support=True,
        style=style,
        full_screen=True,
    )
