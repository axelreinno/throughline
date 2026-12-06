# Roadmap Throughline

Apa yang sengaja **tidak** masuk v0.1, dan syarat untuk menambahkannya. Plan v0.1 ada di [PLAN.md](PLAN.md).

Aturan masuk: sebuah item dikerjakan bila uji coba nyata (PLAN.md T20–T21) atau proyek nyata membuktikan kebutuhannya. Ujian inti vs extension: kalau setiap proyek yang sampai production pasti butuh, masuk inti; kalau tidak, jadi extension.

## v0.2: extension (dipilih 2026-12-06)

| Extension | Titik hook | Wajib? | Isi | Syarat bisa diuji |
|-----------|------------|--------|-----|-------------------|
| `dependency-audit` | `after-verify` | ya | `npm audit` / `osv-scanner` / setara per stack; tolak dependency dengan CVE berat; cek lisensi | sample-app punya dependency + akses jaringan |
| `eval-gate` | `after-verify` | ya | AI app: jalankan `commands.evals`, skor tidak boleh turun dari baseline, baca setiap kasus gagal | sample-app punya fitur AI tiruan + eval set |
| `perf-budget` | `after-verify` | opsional | Web: Lighthouse / ukuran bundle di bawah batas di config | sample-app punya halaman web |
| `a11y-audit` | `after-review` | opsional | Web: axe / pemeriksaan keyboard, label, kontras | sample-app punya halaman web |
| `sonarqube` | `after-verify` | konfigurabel | `sonar-scanner` + baca quality gate; tentukan aturan bila bertentangan dengan `security-audit` | server SonarQube atau token SonarCloud |

Pekerjaan pendukung: perluas `examples/sample-app/` dengan halaman web kecil, fitur AI tiruan beserta eval set, dan beberapa dependency.

## Extension lain (belum dijadwalkan)

- `to-issues` (`after-plan`): task di PLAN.md menjadi GitHub Issues.
- `store-release` (`after-ship`): mobile, unggah ke TestFlight / Play internal.
- `notify` (`after-ship`): ringkasan rilis ke Slack / Discord.
- Katalog / installer extension pihak ketiga (ala `extensions/catalog.json` spec-kit).

## Inti dan workflow

- `throughline-write-architecture` untuk ukuran Large.
- Spec yang tetap hidup (ala OpenSpec) dan integrasi issue tracker.
- Retro setelah ship (ala mattpocock `retro`); selama uji coba, T21 sudah berfungsi sebagai retro.
- Dukungan monorepo (beberapa stack/service per repo): tunggu proyek monorepo nyata.
- Pemantauan setelah deploy (mis. error tracker 30 menit setelah rilis); smoke check dulu.
- Feature flag untuk perubahan berisiko: bergantung tool tiap proyek.

## Tooling

- Slash command pintasan (skill sudah bisa dipanggil `/throughline-*`).
- Eval untuk skill itu sendiri.
- Dukungan Windows untuk skrip dan hook.
