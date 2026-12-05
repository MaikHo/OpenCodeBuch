#!/usr/bin/env python3
"""Deterministische Tests des eng begrenzten Freigabevertrags im Modelllabor."""

import unittest

from model_workflow import AFTER, TARGET, approved_arguments


def edit(path=TARGET, old="ALT,C", new="A,B,C", replace_all=False):
    return {"type": "tool", "name": "edit", "state": {"input": {
        "path": path, "oldString": old, "newString": new, "replaceAll": replace_all
    }}}


class Freigabevertrag(unittest.TestCase):
    def setUp(self):
        self.one_file = {"action": "edit", "resources": [TARGET]}

    def test_geplanter_edit(self):
        self.assertTrue(approved_arguments(self.one_file, [edit()]))

    def test_schreiben_mit_exakten_bytes(self):
        part = {"type": "tool", "name": "write", "state": {"input": {
            "path": TARGET, "content": AFTER
        }}}
        self.assertTrue(approved_arguments(self.one_file, [part]))
        part["state"]["input"]["content"] += "Unerwartet\n"
        self.assertFalse(approved_arguments(self.one_file, [part]))

    def test_falsche_argumente(self):
        for part in (edit(path="../fremd.txt"), edit(old=""), edit(new="X"),
                     edit(replace_all=True), {"type": "text", "text": "Datei passt"}):
            with self.subTest(part=part):
                self.assertFalse(approved_arguments(self.one_file, [part]))

    def test_andere_oder_mehrere_ressourcen(self):
        for resources in ([], ["fremd.txt"], [TARGET, "fremd.txt"]):
            self.assertFalse(approved_arguments({"action": "edit", "resources": resources}, [edit()]))
        self.assertFalse(approved_arguments({"action": "shell", "resources": [TARGET]}, [edit()]))


if __name__ == "__main__":
    unittest.main()
