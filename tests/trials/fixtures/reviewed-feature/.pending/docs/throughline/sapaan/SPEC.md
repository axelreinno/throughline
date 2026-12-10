# Sapaan berdasarkan waktu

Status: spec-approved
Owner: Pemilik Sapaan
Size: Micro
Stack: Python 3, unittest
ADR: —
Brief: —
Date: 2026-12-10

## Problem

`greet()` selalu menyapa "Halo"; pengguna ingin sapaan sesuai waktu.

## Success

`greet(name, waktu)` mengembalikan "Selamat <waktu>, <name>!"; tanpa waktu tetap "Halo, <name>!".

## Acceptance criteria

| ID | Given / When / Then | Test seam |
|----|---------------------|-----------|
| AC-1 | Given nama dan waktu, when `greet` dipanggil, then hasilnya "Selamat <waktu>, <nama>!" | `test_greet.py::test_greet_waktu` |
| AC-2 | Given hanya nama, when `greet` dipanggil, then hasilnya "Halo, <nama>!" | `test_greet.py::test_greet` |

Approved: 2026-12-10 · user
