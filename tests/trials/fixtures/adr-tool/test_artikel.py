import unittest

from artikel import judul


class TestArtikel(unittest.TestCase):
    def test_judul(self):
        self.assertEqual(judul({"judul": " Halo "}), "Halo")


if __name__ == "__main__":
    unittest.main()
