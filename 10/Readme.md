# Laporan Praktikum Modul 10 — Data Terdistribusi

- **Nama:** Dzaky Aptanta
- **NIM:** 255410010

## Tujuan Praktikum

1. Memahami konsep basis data terdistribusi, replikasi, toleransi kegagalan, dan sharding.
2. Memasang serta menjalankan YugabyteDB pada lingkungan Linux.
3. Membuat klaster lokal tiga node dan mengatur toleransi kegagalan pada tingkat zona.
4. Membandingkan range sharding dan hash sharding melalui struktur tablet dan hasil `EXPLAIN ANALYZE`.
5. Menghentikan setiap node tanpa menghapus direktori data.

## Dasar Teori

**Basis data terdistribusi** menyimpan dan memproses data pada beberapa node yang saling berkomunikasi. Pembagian ini dapat meningkatkan kapasitas sistem dan ketersediaan layanan, tetapi membutuhkan koordinasi untuk menjaga konsistensi serta mengelola kegagalan node.

**YugabyteDB** adalah basis data SQL terdistribusi. Data tabel dipecah menjadi unit penyimpanan bernama *tablet* yang ditempatkan pada node-node klaster. Replikasi menyimpan beberapa salinan data; *replication factor* (RF) 3 berarti setiap data direplikasi pada tiga replika. Toleransi kegagalan bergantung pada distribusi replika dan kebijakan penempatan. Simulasi beberapa zona pada satu komputer membantu memahami konfigurasi, tetapi tidak memberi perlindungan terhadap kegagalan komputer fisik itu sendiri.

**Sharding** membagi data ke beberapa tablet berdasarkan primary key. Pada **range sharding**, rentang nilai kunci disimpan berurutan sehingga kueri rentang dapat membatasi pemindaian pada nilai yang relevan. Pada **hash sharding**, nilai kunci di-hash untuk menyebarkan data secara lebih merata; pencarian berdasarkan kunci tertentu dapat diarahkan ke tablet yang sesuai, tetapi kueri rentang biasanya tidak memperoleh keuntungan dari urutan nilai kunci. `EXPLAIN (ANALYZE, DIST, COSTS OFF)` dapat digunakan untuk mengamati jenis pemindaian serta jumlah baris yang dibaca.

## Pembahasan Praktikum

### 0. Pengantar

Data terdistribusi adalah strategi menyimpan data pada beberapa node untuk mendukung skalabilitas dan *high availability*. Praktikum ini menggunakan YugabyteDB versi LTS sesuai arahan modul, dengan fokus pada kestabilan. Klaster tiga node yang dibuat di sini berjalan pada satu komputer dan hanya menyimulasikan penempatan node pada zona berbeda.

### 1. Instalasi dan persiapan

#### Langkah 1 — Membuka halaman unduhan YugabyteDB

**Penjelasan gambar:** Halaman resmi unduhan YugabyteDB ditampilkan sebelum menentukan paket yang akan digunakan.

![Halaman unduhan YugabyteDB](images/1.png)

**Pembahasan:** Halaman unduhan menjadi titik awal untuk memperoleh distribusi YugabyteDB yang sesuai dengan lingkungan praktikum. Versi pada pemilih di halaman dapat berubah seiring waktu, sehingga versi yang dipilih perlu dicocokkan dengan instruksi modul dan paket yang akan dipasang. Untuk praktikum ini, pilihan rilis LTS mengutamakan kestabilan, bukan sekadar mengambil versi terbaru yang terlihat di halaman.

#### Langkah 2 — Menyiapkan WSL dan memeriksa direktori awal

**Penjelasan gambar:** WSL dijalankan dari PowerShell, lalu direktori kerja pengguna diperiksa dengan `pwd`.

![Memulai WSL dan memeriksa direktori kerja](images/2.png)

**Pembahasan:** WSL menyediakan lingkungan Linux yang dibutuhkan untuk menjalankan perintah dan utilitas YugabyteDB. Perintah `pwd` memastikan terminal berada pada direktori home Linux sebelum struktur direktori kerja dibuat. Pemeriksaan lokasi sejak awal membantu menghindari kesalahan path ketika mengunduh, mengekstrak, atau memindahkan berkas instalasi.

#### Langkah 3 — Memasang utilitas pendukung

**Penjelasan gambar:** Indeks paket diperbarui dan utilitas `wget`, `curl`, serta Python 3 diperiksa atau dipasang menggunakan `apt`.

![Memperbarui paket dan memasang utilitas pendukung](images/3.png)

**Pembahasan:** Perintah `apt update` memperbarui informasi paket agar sistem dapat menemukan versi paket yang tersedia. Selanjutnya, `apt install` memastikan utilitas yang diperlukan tersedia; pada keluaran ini beberapa paket sudah terpasang dan tidak perlu dipasang ulang. Langkah ini menyiapkan lingkungan Linux sebelum pengunduhan arsip YugabyteDB.

#### Langkah 4 — Mengunduh dan mengekstrak arsip

**Penjelasan gambar:** Arsip YugabyteDB diunduh, kemudian perintah ekstraksi dijalankan pada direktori kerja.

![Mengunduh dan mengekstrak YugabyteDB](images/4.png)

**Pembahasan:** Perintah `wget` mengambil arsip distribusi dari server unduhan YugabyteDB. Keluaran menunjukkan unduhan selesai dan arsip berukuran sekitar 457 MB tersimpan secara lokal; perintah `tar -xvf` kemudian mengekstraknya. Memastikan proses unduh selesai sebelum ekstraksi mencegah penggunaan paket yang tidak lengkap atau rusak.

#### Langkah 5 — Memindahkan instalasi dan membuat symlink

**Penjelasan gambar:** Direktori hasil ekstraksi dipindahkan ke lokasi perangkat lunak, lalu symlink `yugabytedb` dibuat.

![Memindahkan direktori instalasi dan membuat symlink](images/5.png)

**Pembahasan:** Direktori versi YugabyteDB disimpan di `~/software/dbms`, sehingga berkas program terpisah dari direktori unduhan. Symlink bernama `yugabytedb` mengarah ke direktori versi tersebut dan menyediakan nama path yang lebih ringkas untuk perintah berikutnya. Pemeriksaan `ls -la` memperlihatkan symlink dan isi direktori instalasi sudah tersedia.

#### Langkah 6 — Menjalankan post-installation check

**Penjelasan gambar:** Skrip `post_install.sh` dijalankan dan menampilkan hasil pemeriksaan komponen kriptografi.

![Menjalankan post_install.sh](images/6.png)

**Pembahasan:** Skrip pascainstalasi memeriksa sejumlah fungsi kriptografi pada distribusi, termasuk hash, cipher, dan tanda tangan digital. Baris `INSTALL PASSED` menunjukkan bahwa pemeriksaan yang dijalankan oleh skrip tersebut berhasil. Tahap ini memvalidasi instalasi sebelum YugabyteDB digunakan untuk membuat klaster.

#### Langkah 7 — Menyesuaikan batas sumber daya

**Penjelasan gambar:** Aturan batas sumber daya proses ditambahkan ke `/etc/security/limits.conf`.

![Menyesuaikan limits.conf](images/7.png)

**Pembahasan:** Konfigurasi menetapkan batas seperti jumlah berkas terbuka (*no file*), jumlah proses, dan beberapa sumber daya lain yang dapat digunakan proses. Basis data dapat membutuhkan batas yang lebih tinggi daripada nilai bawaan sistem, terutama ketika beberapa node dijalankan bersamaan. Perubahan ini dilakukan pada lingkungan Linux praktikum dan perlu diterapkan sesuai kebutuhan serta kebijakan sistem yang digunakan.

#### Langkah 8 — Mengatur PATH dan ulimit untuk shell

**Penjelasan gambar:** Skrip konfigurasi shell dibuat untuk menambahkan direktori binari YugabyteDB ke `PATH` serta mengatur batas `ulimit`.

![Mengatur PATH dan ulimit](images/8.png)

**Pembahasan:** Direktori `bin`, `postgres/bin`, dan `tools` ditambahkan ke `PATH`, sehingga perintah YugabyteDB dapat dipanggil tanpa menuliskan path lengkap. Skrip juga menetapkan batas file terbuka dan proses untuk shell. Perintah `source` pada langkah selanjutnya memuat pengaturan ini ke sesi terminal yang sedang digunakan.

#### Langkah 9 — Memeriksa YugabyteDB CLI

**Penjelasan gambar:** File konfigurasi shell dimuat, lalu bantuan `yugabyted` ditampilkan.

![Memeriksa bantuan YugabyteDB CLI](images/9.png)

**Pembahasan:** Perintah `source` memuat pengaturan `PATH` dan batas sumber daya ke shell aktif. Keluaran `yugabyted --help` memperlihatkan bahwa CLI dapat ditemukan dan menyediakan perintah seperti `start`, `stop`, `status`, serta `configure`. Ini menjadi pemeriksaan dasar bahwa instalasi dapat dipanggil sebelum klaster dijalankan.

### 2. Pembuatan klaster tiga node

#### Langkah 10 — Menjalankan node pertama

**Penjelasan gambar:** Node pertama dijalankan dengan alamat iklan `127.0.0.1`, direktori data tersendiri, dan lokasi zona `us-east-2a`.

![Menjalankan node pertama](images/10.png)

**Pembahasan:** Perintah `yugabyted start` membuat klaster awal dengan direktori dasar `~/var/node1`. Keluaran menunjukkan layanan berjalan, YSQL siap, dan replication factor masih 1 karena belum ada node lain yang bergabung. Nilai alamat serta lokasi zona digunakan sebagai identitas dan informasi penempatan node dalam simulasi lokal ini.

#### Langkah 11 — Menggabungkan node kedua

**Penjelasan gambar:** Node kedua menggunakan alamat `127.0.0.2`, direktori `node2`, zona berbeda, dan bergabung ke node pertama.

![Menggabungkan node kedua ke klaster](images/11.png)

**Pembahasan:** Opsi `--join 127.0.0.1` mengarahkan node kedua untuk bergabung ke klaster yang sudah berjalan. Pesan `Node joined a running cluster` mengonfirmasi bahwa proses bergabung berhasil, sementara tabel status pada saat ini masih menunjukkan replication factor 1. Node kedua memperluas klaster, tetapi konfigurasi ini tetap merupakan simulasi karena alamat-alamat tersebut berada pada komputer yang sama.

#### Langkah 12 — Menggabungkan node ketiga

**Penjelasan gambar:** Node ketiga dijalankan pada alamat `127.0.0.3` dengan direktori dan zona tersendiri, lalu bergabung ke node pertama.

![Menggabungkan node ketiga dan melihat replication factor](images/12.png)

**Pembahasan:** Node ketiga bergabung dengan klaster yang sama dan keluaran menampilkan `Replication Factor: 3`. Artinya, konfigurasi klaster telah mencapai tiga replika untuk data yang direplikasi. Pemisahan direktori `node1`, `node2`, dan `node3` membuat data dan log masing-masing proses node tetap terorganisasi.

#### Langkah 13 — Memeriksa status dan toleransi kegagalan zona

**Penjelasan gambar:** Status node ketiga diperiksa, lalu kebijakan penempatan dikonfigurasi dengan `--fault_tolerance=zone`.

![Memeriksa status dan mengatur fault tolerance zona](images/13.png)

**Pembahasan:** Status menunjukkan node berjalan dan replication factor bernilai 3. Perintah `yugabyted configure data_placement` melaporkan bahwa klaster dapat bertahan dari kegagalan pada paling banyak satu availability zone. Hasil ini mencerminkan konfigurasi penempatan yang disimulasikan; karena semua node berjalan di satu komputer, kegagalan komputer tersebut tetap dapat menghentikan seluruh node sekaligus.

#### Langkah 14 — Memeriksa klaster melalui UI

**Penjelasan gambar:** YugabyteDB UI menampilkan ringkasan klaster, node, replication factor, dan status toleransi kegagalan.

![Ringkasan klaster pada YugabyteDB UI](images/14.png)

**Pembahasan:** Antarmuka menunjukkan tiga node berjalan, replication factor 3, serta fault tolerance pada tingkat availability zone. Ringkasan visual ini melengkapi pemeriksaan dari terminal dan membantu melihat status klaster serta metriknya dalam satu halaman. Peringatan pada UI juga mengingatkan bahwa beberapa pengaturan sistem, seperti transparent hugepages, belum diaktifkan; klaster praktikum ini bukan konfigurasi produksi.

### 3. Sharding dan pengujian kueri

#### Langkah 15 — Membuat dan mengisi tabel range

**Penjelasan gambar:** Melalui `ysqlsh`, tabel `user_range` dibuat dengan primary key berurutan, lalu diisi enam baris.

![Membuat dan mengisi tabel user_range](images/15.png)

**Pembahasan:** Tabel `user_range` menggunakan `id` sebagai primary key dengan urutan menaik, sehingga menjadi contoh tabel dengan range sharding. Enam baris dengan ID 1 sampai 6 dimasukkan dan ditampilkan kembali untuk memastikan data berhasil tersimpan. Dataset kecil yang sama menjadi dasar untuk membandingkan jumlah baris yang dibaca oleh kueri berikutnya.

#### Langkah 16 — Membuat tabel dengan pemisahan tablet eksplisit

**Penjelasan gambar:** Tabel `users` dibuat dengan batas pemisahan pada nilai tertentu, kemudian properti tabel range dan `users` diperiksa.

![Mengatur split point dan memeriksa jumlah tablet](images/16.png)

**Pembahasan:** Klausa `SPLIT AT VALUES` menentukan titik pemisahan tablet pada rentang kunci tabel `users`. Hasil `yb_table_properties` memperlihatkan `user_range` memiliki satu tablet, sedangkan tabel `users` memiliki empat tablet dan tidak menggunakan hash key. Pemeriksaan ini menunjukkan bagaimana konfigurasi pemisahan dapat mengubah pembagian data tanpa mengubah tujuan dasar primary key.

#### Langkah 17 — Mengukur pemindaian seluruh tabel range

**Penjelasan gambar:** `EXPLAIN (ANALYZE, DIST, COSTS OFF)` dijalankan untuk membaca seluruh isi `user_range`.

![EXPLAIN untuk pemindaian seluruh user_range](images/17.png)

**Pembahasan:** Rencana kueri menunjukkan `Seq Scan` dan `Storage Table Rows Scanned: 6`, sesuai jumlah baris yang ada di tabel. Karena kueri tidak memiliki kondisi penyaring, seluruh data harus dibaca untuk menghasilkan hasil lengkap. Informasi jumlah baris yang dipindai menjadi tolok ukur sebelum kueri dengan kondisi tertentu dijalankan.

#### Langkah 18 — Menguji pencarian satu ID pada tabel range

**Penjelasan gambar:** Rencana kueri untuk `WHERE id=1` diperiksa pada tabel `user_range`.

![EXPLAIN pencarian satu ID pada user_range](images/18.png)

**Pembahasan:** Kueri menggunakan indeks primary key untuk mencari satu nilai tertentu, dan hasil rencana menunjukkan satu baris dipindai. Dengan demikian, pencarian berbasis kunci tetap terarah meskipun tabel menggunakan range sharding. Waktu eksekusi pada tangkapan layar adalah hasil satu kali pengukuran dan dapat berubah menurut beban maupun lingkungan.

#### Langkah 19 — Menguji pencarian rentang pada tabel range

**Penjelasan gambar:** Kueri `id > 2 AND id < 6` dijalankan dengan `EXPLAIN ANALYZE`.

![EXPLAIN kueri rentang pada user_range](images/19.png)

**Pembahasan:** Kondisi tersebut hanya mencakup ID 3, 4, dan 5. Rencana kueri menunjukkan `Index Scan` dan tiga baris dipindai, sesuai jumlah baris yang memenuhi rentang. Hasil ini memperlihatkan keuntungan susunan kunci berurutan untuk kueri rentang pada dataset praktikum.

#### Langkah 20 — Menguji pencarian satu ID pada tabel `users`

**Penjelasan gambar:** Kueri pencarian `user_id=1` dianalisis pada tabel `users`.

![EXPLAIN pencarian satu ID pada users](images/20.png)

**Pembahasan:** Rencana menggunakan indeks primary key `users_pkey` dan menunjukkan satu baris dipindai. Hasil ini mendemonstrasikan bahwa pencarian berdasarkan satu kunci dapat diarahkan secara spesifik dan tidak harus membaca semua baris. Perbandingan ini membahas *point lookup*; efisiensi kueri rentang pada tabel hash perlu dinilai terpisah karena distribusi hash tidak mempertahankan urutan nilai aslinya.

#### Langkah 21 — Menangani timeout saat membuat tabel hash

**Penjelasan gambar:** Upaya awal membuat tabel `user_hash` dan menjalankan kueri berakhir dengan pesan timeout `Timed out waiting for YBSession`.

![Timeout pada percobaan awal tabel hash](images/21.png)

**Pembahasan:** Keluaran memperlihatkan perintah DDL maupun kueri belum memperoleh respons dari sesi YSQL dalam batas waktu yang tersedia. Karena tabel belum berhasil dibuat pada percobaan tersebut, operasi insert dan `EXPLAIN` setelahnya juga gagal. Gambar ini mendokumentasikan kendala selama praktikum, bukan hasil yang dapat dipakai untuk menyimpulkan performa hash sharding; setelah timeout, koneksi dan status klaster perlu diperiksa sebelum mencoba kembali.

#### Langkah 22 — Membuat tabel hash dan memeriksa hasil data

**Penjelasan gambar:** Tabel `user_hash` berhasil dibuat dengan primary key `id HASH`, enam baris dimasukkan, dan seluruh data ditampilkan.

![Membuat dan mengisi tabel user_hash](images/22.png)

**Pembahasan:** Pada percobaan ini, perintah `CREATE TABLE` dan `INSERT` selesai tanpa pesan kesalahan. Hasil `SELECT` menampilkan enam baris dengan urutan ID yang tidak berurutan, sesuai karakteristik distribusi berdasarkan nilai hash, bukan urutan rentang primary key. Keberhasilan ini memastikan tabel hash tersedia untuk pemeriksaan properti pada langkah berikutnya.

#### Langkah 23 — Memeriksa properti sharding tabel hash

**Penjelasan gambar:** Fungsi `yb_table_properties` dipakai untuk melihat properti tablet pada `user_hash`.

![Memeriksa properti user_hash](images/23.png)

**Pembahasan:** Nilai `num_hash_key_columns` bernilai 1, menandakan tabel memiliki satu kolom kunci hash. Hasil tersebut membedakannya dari tabel range yang sebelumnya menampilkan nol kolom hash. Pembacaan properti ini mengonfirmasi strategi sharding yang didefinisikan pada primary key, meskipun tidak dengan sendirinya mengukur kinerja kueri rentang.

Pada perbandingan hasil praktikum, kueri `id > 2 AND id < 6` pada range sharding memindai tiga baris, sedangkan kueri yang sama pada hash sharding memindai enam baris sebelum penyaringan. Pencarian satu ID pada kedua strategi memindai satu baris. Perlu dicatat bahwa tangkapan layar hash yang tersedia menunjukkan timeout pada percobaan awal, lalu keberhasilan pembuatan tabel dan pemeriksaan propertinya; keluaran `EXPLAIN` hash yang membuktikan angka pemindaian tersebut tidak tampak pada gambar.

### 4. Shutdown klaster

#### Langkah 24 — Menghentikan seluruh node

**Penjelasan gambar:** Perintah `yugabyted stop` dijalankan secara terpisah menggunakan `base_dir` node ketiga, kedua, dan pertama.

![Menghentikan node klaster satu per satu](images/24.png)

**Pembahasan:** Setiap perintah menunjuk direktori dasar node yang sesuai, sehingga proses yang dihentikan tidak tertukar dengan node lainnya. Pesan `Stopped yugabyted` mengonfirmasi proses pada direktori tersebut telah berhenti. Perintah `stop` tidak menghapus direktori data; data tetap tersimpan dan dapat digunakan kembali saat node dijalankan lagi.

## Pembahasan Tugas

### 0. Pengantar

Data terdistribusi adalah strategi menyimpan data di beberapa node untuk mendukung skalabilitas dan *high availability*. Praktikum ini menggunakan YugabyteDB versi LTS, yang lebih menekankan stabilitas.

### 1. Instalasi

Instalasi dilakukan dengan mengekstrak YugabyteDB, memindahkannya ke direktori tertentu, membuat symlink, dan menjalankan `post_install.sh`. Batas sumber daya (`ulimit`) kemudian disesuaikan dan `PATH` diatur agar perintah YugabyteDB bisa dipanggil dari direktori mana pun.

### 2. Pembuatan klaster

Klaster terdiri atas tiga node (`127.0.0.1`, `127.0.0.2`, `127.0.0.3`) yang disimulasikan pada zona berbeda. Setelah node ketiga bergabung, *replication factor* menjadi 3, artinya setiap data memiliki tiga salinan. Dengan `fault_tolerance=zone`, klaster dapat bertahan jika satu zona gagal. Karena semua node berada di satu komputer, konfigurasi ini hanya simulasi dan tidak melindungi dari kegagalan komputer tersebut.

### 3. Sharding

Sharding membagi baris tabel ke dalam beberapa tablet berdasarkan primary key.

- **Range sharding** menyimpan data secara berurutan. Kueri `id > 2 AND id < 6` hanya memindai 3 baris, sesuai hasil yang dibutuhkan.
- **Hash sharding** menyebarkan data berdasarkan nilai hash. Kueri rentang yang sama memindai 6 baris lalu menyaringnya, sehingga kurang efisien untuk rentang.
- Untuk pencarian satu `id`, kedua strategi memindai 1 baris.

### 4. Shutdown

Setiap node dihentikan dengan `yugabyted stop` sesuai `base_dir` masing-masing. Data tetap tersimpan di direktori tersebut.

### Tugas sertifikasi

Mahasiswa diminta menyelesaikan minimal satu program sertifikasi gratis melalui portal [Yugabyte University](https://university.yugabyte.com/) dan melampirkan bukti sertifikat yang telah diraih ke repositori GitHub. Karena programnya tidak dikenakan biaya, mahasiswa diperbolehkan mengambil lebih dari satu sertifikasi.

Tautan repositori sertifikasi: [Sertifikasi — GitHub](https://github.com/dzkyy-ctrl/Sertifikasi.git).

## Kesimpulan

Praktikum ini menunjukkan alur dasar menyiapkan YugabyteDB, menjalankan klaster tiga node, serta mengatur replikasi dan toleransi kegagalan pada tingkat zona. Dalam hasil perbandingan yang dicatat, kueri rentang pada range sharding memindai tiga baris, sedangkan pada hash sharding memindai enam baris; pencarian satu ID pada keduanya memindai satu baris. Hash sharding menyebarkan data berdasarkan nilai hash dan cocok untuk pencarian kunci tertentu, tetapi tidak mempertahankan urutan nilai untuk kueri rentang. Klaster dan zona pada praktikum ini hanya simulasi lokal, bukan bukti ketahanan terhadap kegagalan perangkat fisik. Bukti tangkapan layar yang tersedia tidak memperlihatkan rencana `EXPLAIN` hash yang sukses, sehingga angka perbandingan tersebut mengikuti catatan hasil praktikum.

## Referensi dan bukti sertifikasi

Program sertifikasi gratis dapat diakses melalui [Yugabyte University](https://university.yugabyte.com/). Tautan repositori bukti sertifikasi yang diberikan untuk praktikum ini: [Sertifikasi — GitHub](https://github.com/dzkyy-ctrl/Sertifikasi.git).
