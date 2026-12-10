def greet(name, waktu=None):
    """Sapaan; dengan waktu ("pagi", "siang", "sore", "malam") jadi "Selamat <waktu>, <name>!"."""
    if waktu:
        return f"Selamat {waktu}, {name}!"
    return f"Halo, {name}!"
