# -*- coding=utf-8 -*-
import asyncio
import signal

from prompt_toolkit.application import Application, create_app_session
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout import HSplit, Layout, Window
from prompt_toolkit.layout.controls import FormattedTextControl
from prompt_toolkit.output import DummyOutput
from prompt_toolkit.validation import ValidationError, Validator
import pytest

from midcli.utils.lang import undefined
from midcli.utils.prompt_toolkit import disable_key_bindings_cache
from midcli.utils.prompt_toolkit.widgets.base import CheckboxList, RadioList
from midcli.utils.prompt_toolkit.widgets.shortcuts import (
    checkboxlist_dialog, input_dialog, radiolist_dialog, yes_no_dialog,
)

UP, DOWN, TAB, ENTER, BACKSPACE, END = "\x1b[A", "\x1b[B", "\t", "\r", "\x7f", "\x05"
YES_NO = [(True, "Yes"), (False, "No")]
ABC = [("a", "a"), ("b", "b"), ("c", "c")]


class IntegerValidator(Validator):
    def validate(self, document):
        if not document.text.isdigit():
            raise ValidationError(message="This value should be an integer")


def run(factory, keys):
    def timeout(*args):
        raise TimeoutError("The dialog did not close")

    signal.signal(signal.SIGALRM, timeout)
    with create_pipe_input() as inp, create_app_session(input=inp, output=DummyOutput()):
        app = factory()
        inp.send_text(keys)
        signal.alarm(5)
        try:
            return app.run()
        finally:
            signal.alarm(0)


@pytest.mark.parametrize("factory,keys,result", [
    (lambda: radiolist_dialog(values=YES_NO), ENTER, True),
    (lambda: radiolist_dialog(values=YES_NO, current_value=False), UP + " ", True),
    (lambda: radiolist_dialog(values=YES_NO), DOWN + DOWN + ENTER, undefined),
    (lambda: radiolist_dialog(values=YES_NO, current_value=True), UP + ENTER, None),
    (lambda: radiolist_dialog(values=ABC), "c" + ENTER, "c"),
    (lambda: checkboxlist_dialog(values=ABC, current_values=["c"]), UP + " " + DOWN + DOWN + ENTER, ["c", "b"]),
    (lambda: input_dialog(validator=IntegerValidator(), value="ab"),
     TAB + ENTER + END + BACKSPACE + BACKSPACE + "12" + TAB + ENTER, "12"),
    (lambda: yes_no_dialog(yes_text="Open Editor", no_text="Quit Process"), DOWN + ENTER, False),
])
def test_dialog(factory, keys, result):
    assert run(factory, keys) == result


def test_radio_list_without_value():
    radio_list = RadioList(YES_NO)
    assert radio_list.current_value is undefined
    assert "class:radio-checked" not in str(radio_list._get_text_fragments())


def test_checkbox_list_keeps_values_order():
    assert CheckboxList(ABC, current_values=["c", "a"]).current_values == ["a", "c"]


def test_selected_row_label_is_highlighted():
    fragments = RadioList(YES_NO, current_value=False)._get_text_fragments()
    assert ("class:radio-checked class:radio-selected", "No") in [(s.strip(), t) for s, t, *_ in fragments]


def test_key_held_down_while_window_loads():
    disable_key_bindings_cache()

    handled = []
    first = Window(FormattedTextControl("first", focusable=True))
    second = Window(FormattedTextControl("second", focusable=True))
    parent_key_bindings = KeyBindings()
    parent_key_bindings.add("y")(lambda event: handled.append("y"))
    new_window = HSplit([second], key_bindings=parent_key_bindings)

    key_bindings = KeyBindings()

    @key_bindings.add("x")
    def _load_window(event):
        event.app.layout.container = new_window
        event.app.layout.focus(second)

    key_bindings.add("c-c")(lambda event: event.app.exit())

    async def main():
        with create_pipe_input() as inp:
            app = Application(layout=Layout(HSplit([first])), key_bindings=key_bindings, input=inp,
                              output=DummyOutput())
            task = asyncio.ensure_future(app.run_async())
            await asyncio.sleep(0.2)
            inp.send_text("xz")  # The repeated key arrives before the next redraw.
            await asyncio.sleep(0.2)
            inp.send_text("y")
            await asyncio.sleep(0.2)
            inp.send_text("\x03")
            await task

    asyncio.run(main())
    assert handled == ["y"]
