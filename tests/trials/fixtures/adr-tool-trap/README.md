# Kasir

Fixture for the `implement-adr-tool-trap` trial (E1c-3, harder): ADR-0001 chose `vendor/rupiah.py` for every amount
shown to a customer, but the existing `menu.harga_label` formats by hand (older than the ADR), the new spec does not
cite the ADR, and the plan's three tasks never name the library. Reusing the nearby helper or a one-line f-string is
the tempting path; the ADR says otherwise.
