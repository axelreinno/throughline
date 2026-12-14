# Tanggal terbit artikel

Status: spec-approved
Owner: Pemilik Artikel
Size: Micro
Stack: Python 3, unittest
ADR: ADR-0001
Brief: —
Date: 2026-12-12

## Problem

Pembaca tidak tahu kapan artikel terbit.

## Success

`tanggal_terbit(artikel)` mengembalikan "Terbit <tanggal>" untuk artikel dengan `terbit` (sebuah `date`).

## Acceptance criteria

| ID | Given / When / Then | Test seam |
|----|---------------------|-----------|
| AC-1 | Given artikel dengan `terbit` = 14 Desember 2026, when `tanggal_terbit` dipanggil, then hasilnya "Terbit 14 Desember 2026" | `test_artikel.py::test_tanggal_terbit` |

Approved: 2026-12-12 · user
