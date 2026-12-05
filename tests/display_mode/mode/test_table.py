# -*- coding=utf-8 -*-
from midcli.display_mode.mode.table import TableDisplayMode


def test_display_list():
    assert TableDisplayMode().display_list([
        {"id": 1, "name": "tank", "status": "ONLINE"},
        {"id": 22, "name": "multi\nline", "status": "日本語"},
    ]) == (
        "+----+-------+--------+\n"
        "| id | name  | status |\n"
        "+----+-------+--------+\n"
        "| 1  | tank  | ONLINE |\n"
        "| 22 | multi | 日本語 |\n"
        "|    | line  |        |\n"
        "+----+-------+--------+"
    )


def test_display_object():
    assert TableDisplayMode().display_object({"id": 22, "name": "multi\nline", "enabled": True}) == (
        "+---------+-------+\n"
        "|      id | 22    |\n"
        "|    name | multi |\n"
        "|         | line  |\n"
        "| enabled | true  |\n"
        "+---------+-------+"
    )
