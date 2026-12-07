# Roadmap Throughline

Apa yang sengaja **tidak** masuk v0.1, dan syarat untuk menambahkannya.

Aturan masuk: sebuah item dikerjakan bila uji coba nyata atau proyek nyata membuktikan kebutuhannya. Ujian inti vs extension: kalau setiap proyek yang sampai production pasti butuh, masuk inti; kalau tidak, jadi extension.

## v0.2: extension (dipilih 2026-12-06)

| Extension | Titik hook | Wajib? | Isi | Syarat bisa diuji |
|-----------|------------|--------|-----|-------------------|
| `dependency-audit` | `after-verify` | ya | `npm audit` / `osv-scanner` / setara per stack; tolak dependency dengan CVE berat; cek lisensi | sample-app punya dependency + akses jaringan |
| `eval-gate` | `after-verify` | ya | AI app: jalankan `commands.evals`, skor tidak boleh turun dari baseline, baca setiap kasus gagal | sample-app punya fitur AI tiruan + eval set |
| `perf-budget` | `after-verify` | opsional | Web: Lighthouse / ukuran bundle di bawah batas di config | sample-app punya halaman web |
| `a11y-audit` | `after-review` | opsional | Web: axe / pemeriksaan keyboard, label, kontras | sample-app punya halaman web |
| `release-tag` | `after-ship` | opsional | Buat tag semver dari saran `changelog`, push tag, rilis GitHub/GitLab dengan isi entry changelog | repo uji dengan remote dan `pr: gh` |
| `sonarqube` | `after-verify` | konfigurabel | `sonar-scanner` + baca quality gate; tentukan aturan bila bertentangan dengan `security-audit` | server SonarQube atau token SonarCloud |
| `ui-design` | `after-spec` | opsional | Web/mobile: prototipe tampilan dari layar dan state di SPEC, disetujui user sebelum plan (rincian di bawah) | uji coba (e): portofolio Astro + Svelte |

Pekerjaan pendukung: perluas `examples/sample-app/` dengan halaman web kecil, fitur AI tiruan beserta eval set, dan beberapa dependency.

### `ui-design` (dibangun bersama uji coba e)

Tidak semua aplikasi punya tampilan (API, CLI, worker, integrasi), jadi fase design bukan inti. Rancangannya empat lapis, supaya hanya muncul saat relevan:

1. **Extension opsional, mati secara default.** Tidak ada di jalur utama; diam sampai didaftarkan di `extensions:`.
2. **Ditawarkan sekali per proyek, hanya untuk stack bertampilan.** Saat router membuat config dan `stack.type` adalah `web` atau `mobile`, agent bertanya sekali apakah tahap UI design diaktifkan. Proyek backend, CLI, atau AI tanpa UI tidak pernah ditanya.
3. **Melewati dirinya sendiri per fitur.** Fitur yang tidak menambah atau mengubah layar dilewati otomatis; user bisa bilang "skip design" kapan saja. Setiap lewatan tercatat satu baris di `## Log`, tidak pernah diam-diam.
4. **Dibangun saat uji coba (e)**, proyek pertama yang benar-benar butuh, supaya bentuk prototipe dan gate-nya teruji di proyek nyata, bukan dirancang dari tebakan.

Isi yang direncanakan: baca daftar layar dan state dari SPEC beserta design system atau komponen yang sudah ada di repo → prototipe yang bisa dilihat (mis. HTML statis per layar, semua state) → catat token desain (warna, tipografi, spacing) dan keputusan visual → **gate**: user menyetujui tampilan sebelum write-plan; prototipe menjadi acuan verify. `required: true` tersedia untuk tim yang mewajibkan persetujuan desain.

## Aturan git dan MR (tunggu proyek yang butuh)

- Nomor tiket di branch dan commit (`git.ticket: "PROJ-[0-9]+"`), dicek `commit-msg` dan `pre-push`: untuk tim dengan Jira/Linear.
- Menghormati template MR repo (`.github/pull_request_template.md`): isi template digabung dengan Evidence/Risk/Deferred, bukan ditimpa.
- Reviewer otomatis di ship (`ship.reviewers` atau CODEOWNERS).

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
