# -*- coding=utf-8 -*-
import logging

logger = logging.getLogger(__name__)

__all__ = ["enable_pager", "echo_via_pager"]

pager = False


def enable_pager():
    global pager
    pager = True


def echo_via_pager(text):
    if pager:
        import pydoc
        pydoc.pager(text + "\n")
    else:
        print(text)
