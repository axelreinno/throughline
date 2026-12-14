# ADR-0001: Format tanggal untuk pembaca

Status: Accepted
Date: 2026-12-01
Approved by: Pemilik Artikel

## Context

Tanggal tampil di beberapa tempat dan pernah ditulis berbeda-beda (bulan Inggris, singkatan, urutan lain).

## Decision

Setiap tanggal yang dibaca pembaca diformat dengan `vendor/tanggal.py` (`format_tanggal`). Satu sumber nama bulan.

## Consequences

- Format seragam di semua tampilan; mengubah format cukup di satu tempat.
- Tidak menambah dependency luar; pustaka ada di `vendor/`.
