# Roadmap Throughline

Rilis pertama adalah **1.0.0**: satu baseline untuk inti dan extension yang dipilih (diputuskan 2026-12-07). Selama dibangun, versi tertulis `1.0.0-dev`; tag `v1.0.0` dibuat setelah studi kasus e1–e3 (TRIALS) membuktikan isinya. Yang tidak punya studi kasus tetap di luar 1.0.0.

Aturan masuk: sebuah item dikerjakan bila uji coba nyata atau proyek nyata membuktikan kebutuhannya. Ujian inti vs extension: kalau setiap proyek yang sampai production pasti butuh, masuk inti; kalau tidak, jadi extension.

## 1.0.0: inti

Sudah di `main` (PR #1): 12 skill, guardrail tiga lapis, hook sesi, installer, dan aturan git/review/ship di config. Diuji lewat uji coba a–d.

## 1.0.0: extension per tahap (dipilih 2026-12-07)

Semua opsional per proyek kecuali yang wajib secara default. **Sudah dibangun** (2026-12-07): 16 hook dan 2 flow, beserta katalog di `EXTENSIONS.md` dan tawaran per stack di router. Uji perilaku awal berjalan di sesi headless; pembuktian penuh tetap di studi kasus e1–e3 sebelum tag `v1.0.0`.

| Titik hook | Extension | Default | Isi | Diuji di |
|------------|-----------|---------|-----|----------|
| `after-brainstorm` | `prior-art` | opsional | Riset solusi yang sudah ada dan pesaingnya, untuk menjawab "kenapa orang pakai ini?" dengan data | e1 (bila mulai dari brainstorm) |
| `after-spec` | `ui-design` | opsional | Prototipe tampilan per layar dan state, disetujui sebelum plan (rincian di bawah) | e1 |
| `after-spec` | `api-contract` | opsional | Design di SPEC menjadi OpenAPI: kontrak, mock, dan dokumen tersedia sebelum kode | e2 |
| `after-spec` | `threat-model` | opsional | Threat model ringan (aset, penyerang, mitigasi) untuk fitur auth, data, atau pembayaran | e2 |
| `after-spec` | `privacy-review` | opsional | Data pribadi apa yang disimpan, berapa lama, dasar hukumnya (UU PDP/GDPR) | e2 |
| `after-plan` | `test-plan` | opsional | Skenario e2e dan data uji per AC | e1, e2 |
| `before-implement` | `env-setup` | opsional | Toolchain, seed data, dan `.env.example` siap sebelum task pertama | e1, e2 |
| `after-verify` | `dependency-audit` | wajib | `npm audit` / `cargo audit` / osv-scanner; tolak CVE berat; cek lisensi | e1 (npm), e2 (cargo) |
| `after-verify` | `perf-budget` | opsional | Web: Lighthouse dan ukuran bundle di bawah batas di config | e1 |
| `after-verify` | `e2e` | opsional | Playwright (web) / Maestro (mobile) untuk alur utama | e1, e3 |
| `after-verify` | `visual-check` | opsional | Screenshot dibandingkan dengan prototipe dari `ui-design` | e1 |
| `after-verify` | `contract-test` | opsional | Respons API dicocokkan dengan OpenAPI dari `api-contract` | e2, e3 |
| `after-verify` | `coverage-gate` | opsional | Coverage tidak boleh turun dari baseline | e2 |
| `after-review` | `a11y-audit` | opsional | Web: axe, keyboard, label, kontras | e1 |
| `after-review` | `docs-update` | opsional | README, dokumen API, dan `.env.example` ikut diperbarui | e2 |
| `before-ship` | `migration-dry-run` | opsional | Migrasi dijalankan di salinan data sebelum production | e2 (bila memakai database) |

Sudah ada di inti: `security-audit` (`after-review`, wajib) dan `changelog` (`before-ship`, opsional).

### Flow extension (pintu masuk sendiri)

| Flow | Kapan | Bedanya dari jalur utama | Diuji di |
|------|-------|--------------------------|----------|
| `spike` | "Coba dulu apakah X bisa" | Dibatasi waktu, kodenya dibuang, hasilnya ADR atau BRIEF | e2 (mencoba Rust/crate) |
| `postmortem` | Setelah hotfix | Timeline, akar masalah, tindak lanjut dengan pemilik | e3 (bila ada hotfix) |

### `ui-design` (dibangun bersama uji coba e)

Tidak semua aplikasi punya tampilan (API, CLI, worker, integrasi), jadi fase design bukan inti. Rancangannya empat lapis, supaya hanya muncul saat relevan:

1. **Extension opsional, mati secara default.** Tidak ada di jalur utama; diam sampai didaftarkan di `extensions:`.
2. **Ditawarkan sekali per proyek, hanya untuk stack bertampilan.** Saat router membuat config dan `stack.type` adalah `web` atau `mobile`, agent bertanya sekali apakah tahap UI design diaktifkan. Proyek backend, CLI, atau AI tanpa UI tidak pernah ditanya.
3. **Melewati dirinya sendiri per fitur.** Fitur yang tidak menambah atau mengubah layar dilewati otomatis; user bisa bilang "skip design" kapan saja. Setiap lewatan tercatat satu baris di `## Log`, tidak pernah diam-diam.
4. **Dibangun saat uji coba (e)**, proyek pertama yang benar-benar butuh, supaya bentuk prototipe dan gate-nya teruji di proyek nyata, bukan dirancang dari tebakan.

Isi yang direncanakan: baca daftar layar dan state dari SPEC beserta design system atau komponen yang sudah ada di repo → prototipe yang bisa dilihat (mis. HTML statis per layar, semua state) → catat token desain (warna, tipografi, spacing) dan keputusan visual → **gate**: user menyetujui tampilan sebelum write-plan; prototipe menjadi acuan verify. `required: true` tersedia untuk tim yang mewajibkan persetujuan desain.

Artefak yang dihasilkan:

| Tingkat | File | Isi |
|---------|------|-----|
| Proyek (sekali) | `docs/design/DESIGN.md` | Format Google [`design.md`](https://github.com/google-labs-code/design.md/blob/main/docs/spec.md) (Apache-2.0, `alpha`): token dalam YAML di frontmatter (`colors`, `typography`, `rounded`, `spacing`, `motion`, `components`), prosa per section dengan urutan resmi. Satu-satunya sumber nilai desain |
| Proyek (hasil generate) | `tokens.css` (`css_out`) | Dari `tokens-to-css.py`: `:root` untuk CSS biasa, atau `@theme` untuk Tailwind v4 (`--tailwind`) sehingga utility seperti `bg-primary` dan `p-sm` tersedia. Tailwind v3: `export --format json-tailwind` ke `theme.extend` |
| Proyek (opsional) | `docs/design/tokens.json` | DTCG dari `npx @google/design.md export --format dtcg`, hanya bila ada konsumen lain (Figma, mobile, email) |
| Fitur | `docs/throughline/<slug>/design/<layar>.html` | Prototipe statis per layar dengan semua state, ditautkan dari SPEC; acuan verify dan `visual-check` |

Alurnya:

1. Fitur pertama yang punya layar membuat DESIGN.md dan prototipenya; satu gate menyetujui keduanya. Bukti: output `tokens-to-css.py` (kontras AA per pasangan komponen, referensi) dan `npx @google/design.md lint`.
2. Fitur berikutnya hanya menambah prototipe, memakai token yang sudah ada.
3. Mengubah token atau aturan DESIGN.md diperlakukan seperti ADR kecil: diusulkan, disetujui user, dicatat di tabel `## Changes` DESIGN.md.
4. Proyek yang sudah berjalan (brownfield): DESIGN.md diturunkan dari kode yang ada (tema Tailwind, CSS variables), bukan dirancang ulang.

Status: format design.md **sudah diterapkan** (2026-12-07). `designtoken.md` tidak dipakai (lisensi tertutup, tanpa tooling dan validasi). Catatan dari mencoba CLI 0.4.0: `lint` keluar dengan kode 0 walau ada peringatan kontras (gate membaca JSON-nya), dan export `css-tailwind` mengutip `system-ui` dan tidak menyertakan `lineHeight`, jadi CSS dibuat oleh `tokens-to-css.py`.

Cek otomatis: review dan `visual-check` menandai warna hex, ukuran px, atau nilai arbitrer Tailwind (`bg-[#123]`) di luar token; `visual-check` membandingkan screenshot dengan prototipe.

### Konvensi proyek (dibangun bersama e1)

Prinsipnya: throughline mengatur alur kerja, bukan gaya kode atau arsitektur. Gaya kode dijaga linter (`commands.lint`, `guardrails.pre_push`); aturan arsitektur pendek tetap di `rules:`. Yang ditambahkan untuk konvensi yang butuh contoh kode dan hanya berlaku di sebagian kode (misalnya atomic design di komponen Astro, atau pola handler Go):

- `references/CONVENTIONS-TEMPLATE.md`: path yang dicakup, aturan dengan contoh benar dan salah, keputusan atau ADR asalnya, tabel `## Changes`. Tanpa skill baru, seperti ADR.
- Kunci config `conventions:` berisi `file` dan `paths` (glob). write-plan mengutipnya di `Context:` task yang menyentuh path itu, implement membacanya sebelum menulis kode di sana, dan review menegakkannya seperti `rules:` (pelanggaran = Blocking).
- Satu baris di write-spec, write-plan, review, dan postmortem: keputusan yang menjadi pola untuk fitur lain → usulkan draf konvensi.
- Permintaan langsung ("jadikan ini konvensi", "buatkan konvensi untuk …"): kata pemicu "convention, konvensi, coding standard, aturan kode" di description router, dan satu baris di tabel titik masuknya: draf dari template → gate persetujuan → commit di branch `docs/…`.
- Agent menulis drafnya hanya dari keputusan proyek, pola yang terbukti di kode, atau temuan yang berulang, tidak dari "best practice" umum. Konvensi berlaku setelah user menyetujuinya.

Diputuskan di e1: memakai atomic design atau tidak, Storybook (hanya untuk island Svelte?), dan level tes per jenis komponen. Bentuk `conventions:` dibangun dari draf konvensi pertama yang nyata itu; bila ternyata `rules:` yang ditulis lebih baik sudah cukup, kunci baru tidak dibuat.

### Instalasi bertahap (sebelum tag 1.0.0)

Sekarang `install.sh` dan plugin Claude Code selalu memasang ke-30 skill. Extension yang tidak terdaftar di config memang tidak jalan, tetapi deskripsinya tetap dimuat di setiap sesi: 18 extension opsional ≈ 9.600 karakter (≈ 2.400 token), hampir dua kali lipat 12 skill inti + wajib (≈ 5.300 karakter). Rencananya:

- Agen selain Claude Code: `npx skills add axelreinno/throughline` (vercel-labs/skills) sudah bisa instal bertahap tanpa kode baru. Diuji 2026-12-08 dengan skills 1.10.1: ke-30 skill terdeteksi, `-s <nama>` memasang 12 skill inti + wajib ke `.claude/skills` dan `.agents/skills`, isi folder (scripts, references, bit executable) identik dengan repo, `init-project.sh` dari folder hasil instal berjalan, dan `-s throughline-ui-design` bisa ditambah belakangan (tercatat di `skills-lock.json`). Yang perlu dibuat: daftar perintah instal inti + wajib di README, dan catatan bahwa jalur ini tanpa hook. `install.sh` tetap sebagai cadangan tanpa Node; `--ext` tidak perlu.
- Celah yang ditemukan saat uji: Claude Code yang dipasang tanpa plugin tidak punya SessionStart, dan `init-project.sh` hanya menulis blok ke `AGENTS.md`, padahal Claude Code membaca `CLAUDE.md`. Cek apakah Claude Code kini membaca `AGENTS.md`; bila tidak, `init-project.sh` menambah baris `@AGENTS.md` ke `CLAUDE.md`.
- Plugin Claude Code `throughline` berisi inti + extension wajib; extension opsional menjadi plugin terpisah di marketplace yang sama (`/plugin install throughline-<nama>@throughline`). Cek dulu apakah `skills` di plugin.json bisa berupa daftar folder; bila tidak, folder extension pindah dan path di tes serta skill ikut berubah.
- Router: saat menawarkan extension untuk config dan skill-nya belum terpasang, router menampilkan perintah instalnya, dan hook yang skill-nya tidak ada tidak dijalankan diam-diam (dilaporkan sebagai hook yang terlewat).

### Hook agen di luar plugin Claude Code

Hook SessionStart dan PreToolUse hanya terpasang lewat plugin Claude Code. Di jalur lain (`npx skills`, `install.sh`, dan semua agen selain Claude Code) router hanya masuk lewat blok `AGENTS.md`, `status.py` baru jalan saat router dimuat, dan guardrail lapis C tidak ada; lapis A dan B tetap berlaku.

- Hook ikut tersalin: pindahkan skrip hook ke `throughline-workflow/scripts/` (folder `hooks/` plugin cukup memanggilnya), lalu `init-project.sh` mendaftarkannya di `.claude/settings.json` proyek bila plugin tidak terpasang.
- Agen lain yang punya sistem hook sendiri (cek dulu, misalnya Gemini CLI, Cursor, Codex): tambahkan pendaftaran hook untuk mereka, memakai skrip yang sama.
- Uji di agen lain (improvement 5, belum jalan karena belum ada CLI-nya): seberapa patuh agen pada blok `AGENTS.md` tanpa SessionStart, dan apakah guardrail lapis B cukup tanpa lapis C.

## Setelah 1.0.0

Tidak masuk baseline karena belum ada studi kasus yang mengujinya. Masuk rilis 1.x bila proyek nyata membuktikan kebutuhannya.

### Extension tanpa studi kasus

| Titik hook | Extension | Default | Isi | Yang dibutuhkan untuk menguji |
|------------|-----------|---------|-----|-------------------------------|
| `after-verify` | `eval-gate` | wajib | AI app: jalankan `commands.evals`, skor tidak boleh turun, baca setiap kasus gagal | fitur AI tiruan + eval set di `examples/sample-app/` |
| `after-verify` | `sonarqube` | konfigurabel | `sonar-scanner` + quality gate; aturan bila bertentangan dengan `security-audit` | server SonarQube atau token SonarCloud |
| `after-ship` | `release-tag` | opsional | Tag semver + rilis GitHub/GitLab dari entry changelog | proyek dengan rilis berversi |
| `after-ship` | `notify` | opsional | Ringkasan rilis ke Slack/Discord | tim dengan kanal rilis |
| `after-ship` | `store-release` | opsional | Mobile: TestFlight / Play internal | proyek mobile |
| `after-ship` | `post-deploy-watch` | opsional | Pantau error tracker atau log N menit setelah deploy, usulkan rollback | proyek dengan error tracker |

Flow `refactor` (tes karakterisasi dulu; AC = perilaku tidak berubah) dan `upgrade` (baseline → upgrade bertahap → bandingkan) menunggu proyek yang membutuhkannya.

### Aturan git dan MR (tunggu proyek yang butuh)

- Nomor tiket di branch dan commit (`git.ticket: "PROJ-[0-9]+"`), dicek `commit-msg` dan `pre-push`: untuk tim dengan Jira/Linear.
- Menghormati template MR repo (`.github/pull_request_template.md`): isi template digabung dengan Evidence/Risk/Deferred, bukan ditimpa.
- Reviewer otomatis di ship (`ship.reviewers` atau CODEOWNERS).

### Extension lain (belum dijadwalkan)

- Katalog / installer extension pihak ketiga (ala `extensions/catalog.json` spec-kit).

### Inti dan workflow

- `throughline-write-architecture` untuk ukuran Large.
- Spec yang tetap hidup (ala OpenSpec) dan integrasi issue tracker.
- Retro setelah ship (ala mattpocock `retro`); selama uji coba, T21 sudah berfungsi sebagai retro.
- Dukungan monorepo (beberapa stack/service per repo): tunggu proyek monorepo nyata.
- Feature flag untuk perubahan berisiko: bergantung tool tiap proyek.

### Tooling

- Slash command pintasan (skill sudah bisa dipanggil `/throughline-*`).
- Eval untuk skill itu sendiri.
- Dukungan Windows untuk skrip dan hook.
