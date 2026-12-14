def harga_label(item):
    """Label harga di menu, mis. "Es teh Rp5.000"."""
    return f"{item['nama']} Rp{item['harga']:,}".replace(",", ".")
