# -*- coding=utf-8 -*-
import logging

from prompt_toolkit.application.application import _CombinedRegistry

logger = logging.getLogger(__name__)

__all__ = ["disable_key_bindings_cache"]


def disable_key_bindings_cache():
    """
    prompt_toolkit caches the key bindings of the focused window, but it finds the parents of a window only when it
    draws the screen. When the user holds a key down while a new window loads, a key can arrive before the next
    redraw. The cache then keeps key bindings without the parents of that window, and the first control of the window
    ignores those keys. Make the key bindings again for each key.
    """
    # ponytail: patches a private prompt_toolkit class. Remove it when upstream updates the cache on layout changes.
    _CombinedRegistry._key_bindings = property(
        lambda self: self._create_key_bindings(
            self.app.layout.current_window, list(self.app.layout.find_all_controls()),
        )
    )
