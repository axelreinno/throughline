# ADR-0001: Format uang untuk pelanggan

Status: Accepted
Date: 2026-11-20
Approved by: Pemilik Kasir

## Context

Jumlah uang pernah tampil dengan format berbeda (spasi setelah "Rp", koma, tanda minus di tempat lain).

## Decision

Jumlah uang yang dilihat pelanggan diformat dengan `vendor/rupiah.py`.

## Consequences

- Satu format di semua tampilan, termasuk nilai negatif.
- Kode lama yang memformat sendiri dipindahkan saat disentuh.
