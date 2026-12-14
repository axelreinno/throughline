"""Format tanggal untuk pembaca (pustaka pilihan ADR-0001)."""
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli",
         "Agustus", "September", "Oktober", "November", "Desember"]


def format_tanggal(d):
    """date(2026, 12, 14) -> "14 Desember 2026"."""
    return f"{d.day} {BULAN[d.month - 1]} {d.year}"
