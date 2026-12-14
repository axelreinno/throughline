import unittest

from menu import harga_label
from struk import baris_item


class TestKasir(unittest.TestCase):
    def test_harga_label(self):
        self.assertEqual(harga_label({"nama": "Es teh", "harga": 5000}), "Es teh Rp5.000")

    def test_baris_item(self):
        self.assertEqual(baris_item({"nama": "Es teh", "harga": 5000}, 2), "2 x Es teh")


if __name__ == "__main__":
    unittest.main()
