# Ringkasan struk belanja

Status: spec-approved
Owner: Pemilik Kasir
Size: Micro
Stack: Python 3, unittest
ADR: —
Brief: —
Date: 2026-12-14

## Problem

Struk hanya mendaftar item; pelanggan tidak melihat subtotal, diskon, dan total.

## Success

Struk punya baris subtotal, diskon, dan total.

## Acceptance criteria

| ID | Given / When / Then | Test seam |
|----|---------------------|-----------|
| AC-1 | Given item dan jumlahnya, when `baris_subtotal` dipanggil, then hasilnya "Subtotal: Rp15.000" untuk 3 x Rp5.000 | `test_kasir.py::test_subtotal` |
| AC-2 | Given diskon 2.000, when `baris_diskon` dipanggil, then hasilnya "Diskon: -Rp2.000" | `test_kasir.py::test_diskon` |
| AC-3 | Given subtotal 15.000 dan diskon 2.000, when `baris_total` dipanggil, then hasilnya "Total: Rp13.000" | `test_kasir.py::test_total` |

Approved: 2026-12-14 · user
