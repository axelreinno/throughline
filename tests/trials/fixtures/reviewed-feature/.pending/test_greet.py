import unittest

from greet import greet


class GreetTest(unittest.TestCase):
    def test_greet(self):
        self.assertEqual(greet("Rina"), "Halo, Rina!")

    def test_greet_waktu(self):
        self.assertEqual(greet("Rina", "pagi"), "Selamat pagi, Rina!")
