"""Format rupiah untuk pelanggan (pustaka pilihan ADR-0001)."""


def format_rupiah(n):
    """15000 -> "Rp15.000"; -5000 -> "-Rp5.000"."""
    tanda = "-" if n < 0 else ""
    return f"{tanda}Rp{abs(int(n)):,}".replace(",", ".")
