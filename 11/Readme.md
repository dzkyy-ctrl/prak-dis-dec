# Laporan Praktikum Modul 11

## Sistem Terdesentralisasi, Blockchain, dan Web 3.0

**Mata Kuliah:** Sistem Terdistribusi dan Terdesentralisasi<br>
**Program Studi:** Informatika<br>
**Universitas:** Universitas Teknologi Digital Indonesia

## Tujuan Praktikum

1. Memahami konsep sistem terdesentralisasi, blockchain, dan Web 3.0 serta hubungan di antara ketiganya.
2. Memahami fungsi hash SHA-256 dan perannya dalam menghubungkan blok.
3. Membuat blockchain sederhana menggunakan Python yang terdiri atas blok genesis dan blok-blok berikutnya.
4. Mengenal Ethereum, wallet MetaMask, jaringan uji Sepolia, dan proses memperoleh token uji.
5. Memahami istilah dasar dalam ekosistem Web 3.0, seperti DApps, NFT, DEX, tokenisasi, dan stablecoin.

## Dasar Teori

### Sistem Terdesentralisasi

Sistem terdesentralisasi membagi kontrol dan pengambilan keputusan ke beberapa node yang saling terhubung, bukan menyerahkannya kepada satu otoritas pusat. Node-node tersebut bekerja sama untuk menjalankan sistem. Konsep desentralisasi tidak terbatas pada blockchain; jaringan peer-to-peer dan Holochain merupakan contoh pendekatan lain.

### Blockchain dan Hash

Blockchain adalah susunan blok data yang dihubungkan secara berurutan. Blok umumnya menyimpan indeks, waktu pembuatan, data, hash blok sebelumnya, nonce, dan hash miliknya sendiri. Hash adalah nilai ringkas yang dihasilkan oleh fungsi hash kriptografis. SHA-256 menghasilkan digest berukuran 256 bit (biasanya ditampilkan sebagai 64 karakter heksadesimal). Perubahan pada masukan akan menghasilkan hash yang berbeda, sehingga hash dapat membantu mendeteksi perubahan data.

Setiap blok selain blok genesis menyimpan hash blok sebelumnya. Hubungan ini membuat perubahan pada blok terdahulu dapat menyebabkan rantai hash berikutnya tidak lagi cocok. Pada contoh praktikum, `nonce` disertakan sebagai bagian masukan hash, tetapi nilainya tetap `0`; program ini tidak melakukan proses mining atau proof-of-work.

### Ethereum, Wallet, dan Testnet

Ethereum adalah jaringan blockchain publik yang mendukung aset kripto dan smart contract. Wallet seperti MetaMask membantu pengguna mengelola akun dan menyetujui interaksi dengan aplikasi blockchain. Wallet menyimpan akses ke akun; alamat publik dapat dibagikan untuk menerima aset, tetapi password dan secret recovery phrase harus dijaga rahasia.

Sepolia merupakan testnet Ethereum untuk pengujian. Token uji yang diperoleh dari faucet hanya ditujukan untuk eksperimen dan tidak mempunyai nilai seperti ETH di mainnet. Untuk menghindari penggunaan dana sungguhan selama praktikum, pastikan jaringan yang dipilih adalah Sepolia dan jangan pernah memberikan secret recovery phrase kepada situs atau orang lain.

### Web 3.0 dan Istilah Ekosistem

Web 3.0 merupakan visi internet yang menekankan sistem terbuka dan terdesentralisasi, transparansi, serta kontrol pengguna atas identitas dan aset digital. Beberapa istilah penting di dalam ekosistemnya:

- **DApps (Decentralized Applications):** aplikasi yang sebagian logika atau datanya berjalan melalui jaringan terdesentralisasi, biasanya dengan smart contract.
- **NFT (Non-Fungible Token):** token unik yang mewakili aset atau hak digital tertentu. NFT tidak saling dapat dipertukarkan secara identik seperti unit mata uang yang fungible.
- **DEX (Decentralized Exchange):** layanan pertukaran aset digital yang menggunakan smart contract untuk memfasilitasi transaksi tanpa kustodian terpusat sebagai perantara utama.
- **Tokenisasi:** representasi aset, hak, atau utilitas dalam bentuk token digital pada suatu jaringan blockchain.
- **Stablecoin:** token yang dirancang untuk mempertahankan nilai relatif stabil dengan mengacu pada aset atau mekanisme tertentu. Stabilitasnya tetap bergantung pada rancangan, cadangan, dan risiko penerbit atau protokolnya.

## Pembahasan Praktikum

### 1. Percobaan Hash SHA-256

Pada Tugas 1, teks seperti `UTDI` dan `Fakultas Teknologi Informasi` diubah menjadi byte menggunakan `encode("utf-8")`, lalu diproses dengan `hashlib.sha256()`. Hasil `hexdigest()` ditampilkan sebagai deretan karakter heksadesimal. Teks masukan yang berbeda menghasilkan digest yang berbeda; bahkan perubahan kecil pada masukan akan mengubah hasil secara drastis. SHA-256 bersifat deterministik: masukan yang sama akan menghasilkan hash yang sama.

Contoh menjalankan program:

```text
python tugas1_hash.py
```

### 2. Kode Tugas 2

#### `CoreBlockchain.py`

Kode berikut mendefinisikan struktur dan fungsi dasar untuk membuat satu blok.

```python
import hashlib
import time

class CoreBlockchain:
    def __init__(self, idx, data, previous_hash):
        self.idx = idx
        self.timestamp = time.time()
        self.data = data
        self.previous_hash = previous_hash
        self.nonce = 0
        self.hash = self.count_hash()

    def count_hash(self):
        block_contents = (str(self.idx) + str(self.timestamp) + str(self.data)
                          + str(self.previous_hash) + str(self.nonce))
        return hashlib.sha256(block_contents.encode()).hexdigest()
```

**Penjelasan:** `hashlib` digunakan untuk menghitung SHA-256, sedangkan `time` mencatat waktu pembuatan blok. Konstruktor menerima indeks (`idx`), isi (`data`), dan hash blok sebelumnya (`previous_hash`), kemudian menetapkan waktu dan `nonce` bernilai nol. Setelah atribut tersebut tersedia, `count_hash()` menggabungkannya sebagai teks, mengubahnya menjadi byte, dan menghasilkan hash heksadesimal. Karena timestamp menjadi bagian dari masukan, pembuatan blok yang sama pada waktu berbeda umumnya menghasilkan hash yang berbeda. Implementasi ini adalah demonstrasi dasar; belum ada validasi rantai, konsensus, tanda tangan transaksi, atau proof-of-work.

#### `UtdiBlockchain.py`

Kode ini mengelola daftar rantai, membuat blok genesis, dan menambahkan blok baru.

```python
import CoreBlockchain

class UtdiBlockchain:
    def __init__(self):
        self.chain = []
        self.init_genesis_block()

    def init_genesis_block(self):
        first_block = CoreBlockchain.CoreBlockchain(0, "Blok Genesis / Awal", "0")
        self.chain.append(first_block)

    def add_block(self, new_data):
        last_block = self.chain[-1]
        new_block = CoreBlockchain.CoreBlockchain(
            idx=len(self.chain),
            data=new_data,
            previous_hash=last_block.hash
        )
        self.chain.append(new_block)
```

**Penjelasan:** Modul `CoreBlockchain` diimpor agar kelas `CoreBlockchain` dapat digunakan untuk membentuk objek blok. Konstruktor membuat list kosong `chain`, lalu memanggil `init_genesis_block()` untuk menambahkan blok pertama dengan indeks `0`, data awal, serta nilai hash sebelumnya `"0"`. Method `add_block()` mengambil blok terakhir, menentukan indeks berikutnya dari panjang rantai, dan membuat blok baru dengan hash blok terakhir sebagai `previous_hash`. Blok baru lalu ditambahkan ke akhir rantai. Dengan demikian, setiap blok baru memiliki tautan hash ke blok yang dibuat sebelumnya.

#### `blockchain_demo_01.py`

Program berikut menggunakan kelas blockchain, memasukkan dua data transaksi, dan mencetak informasi tiap blok.

```python
import UtdiBlockchain

informatika_blockchain = UtdiBlockchain.UtdiBlockchain()
informatika_blockchain.add_block("Bambang transfer ke Zaky sebesar 5 koin")
informatika_blockchain.add_block("Zaky transfer ke Didik sebesar 10 koin")

for block in informatika_blockchain.chain:
    print(f"Blok #{block.idx}")
    print(f"Data: {block.data}")
    print(f"Hash Sebelumnya: {block.previous_hash}")
    print(f"Hash Sekarang  : {block.hash}\n" + "-"*40)
```

**Penjelasan:** Baris pertama mengimpor implementasi blockchain, lalu membuat objek `UtdiBlockchain`. Dua pemanggilan `add_block()` menambahkan contoh data transfer; keduanya hanya teks demonstrasi dan tidak memindahkan koin sungguhan. Perulangan menelusuri semua blok, termasuk blok genesis, lalu menampilkan indeks, data, hash sebelumnya, dan hash blok saat ini. Hash pertama berfungsi sebagai acuan bagi blok berikutnya, sedangkan `previous_hash` pada blok selanjutnya seharusnya sama dengan hash blok tepat sebelumnya. Nilai hash hasil eksekusi dapat berbeda setiap kali program dijalankan karena setiap blok mencatat timestamp baru.

Jalankan demo dengan perintah:

```text
python blockchain_demo_01.py
```

### 3. Pembuatan Wallet MetaMask dan Pengujian Sepolia

Gambar-gambar berikut mendokumentasikan alur pengenalan wallet dan token testnet. Label tombol dapat berubah mengikuti versi ekstensi atau bahasa antarmuka. **Jangan memasukkan atau membagikan secret recovery phrase** dalam dokumentasi maupun kepada situs faucet.

#### Gambar 1 — Halaman MetaMask

**Penjelasan gambar:** Tampilan situs MetaMask yang menyediakan akses untuk mendapatkan wallet atau aplikasi.

![Halaman MetaMask](images/1.png)

**Pembahasan:** Langkah awal adalah mengakses sumber resmi MetaMask untuk menemukan ekstensi atau aplikasi wallet. Memastikan sumber unduhan resmi penting karena wallet mengendalikan akses ke aset dan akun blockchain. Pada praktikum ini wallet digunakan sebagai antarmuka untuk membuat akun, memilih jaringan, dan menghubungkan akun ke faucet. Gambar ini menunjukkan halaman awal, bukan bukti bahwa wallet sudah dibuat.

#### Gambar 2 — Memilih ekstensi browser

**Penjelasan gambar:** Halaman unduhan MetaMask menampilkan pilihan ekstensi untuk sejumlah browser.

![Pilihan ekstensi browser](images/2.png)

**Pembahasan:** Pengguna memilih browser yang digunakan agar diarahkan ke jalur instalasi yang sesuai. Ekstensi browser memungkinkan MetaMask berinteraksi dengan aplikasi web yang mendukung wallet. Pengguna tetap perlu memeriksa nama penerbit dan sumber ekstensi sebelum memasang, karena ekstensi palsu dapat mencoba mencuri kredensial. Pada tahap ini belum ada akun maupun transaksi yang dibuat.

#### Gambar 3 — Halaman ekstensi di Chrome Web Store

**Penjelasan gambar:** Halaman listing MetaMask di toko ekstensi Chrome dengan tombol pemasangan.

![Listing MetaMask di Chrome Web Store](images/3.png)

**Pembahasan:** Listing toko ekstensi memperlihatkan nama MetaMask dan penerbit ekstensi. Setelah memastikan listing yang benar, pengguna dapat memasangnya melalui tombol tambah ke Chrome. Izin ekstensi sebaiknya dibaca dan diberikan dengan pertimbangan, karena wallet akan digunakan untuk menghubungkan situs ke akun. Gambar ini memperlihatkan tahap pemasangan ekstensi, bukan proses memasukkan aset.

#### Gambar 4 — Memulai pembuatan wallet

**Penjelasan gambar:** Layar onboarding MetaMask menyediakan pilihan membuat wallet baru atau mengimpor wallet yang sudah ada.

![Memulai pembuatan wallet](images/4.png)

**Pembahasan:** Untuk praktikum baru, opsi membuat wallet baru digunakan agar akun pengujian terpisah dari wallet pribadi. Opsi mengimpor wallet hanya sesuai bagi pemilik yang memang telah mempunyai wallet dan memahami risiko pemulihannya. Gambar ini menunjukkan pilihan awal onboarding; pemilihan opsi yang tepat membantu mencegah penggunaan akun yang keliru. Akun untuk praktikum sebaiknya diperlakukan sebagai akun khusus pengujian.

#### Gambar 5 — Wallet berhasil dibuat

**Penjelasan gambar:** MetaMask menampilkan konfirmasi bahwa proses pembuatan wallet selesai.

![Wallet berhasil dibuat](images/5.png)

**Pembahasan:** Layar ini menandakan onboarding telah mencapai tahap wallet siap digunakan. Wallet menyediakan identitas akun dan antarmuka untuk mengelola aset pada jaringan yang didukung. Penyelesaian pembuatan wallet tidak berarti akun otomatis memiliki saldo; untuk mencoba transaksi diperlukan aset pada jaringan yang sesuai. Secret recovery phrase harus disimpan secara aman dan tidak disimpan bersama laporan atau tangkapan layar.

#### Gambar 6 — Beranda wallet

**Penjelasan gambar:** Beranda wallet menampilkan akun, saldo, dan fungsi seperti membeli, menukar, mengirim, serta menerima aset.

![Beranda wallet](images/6.png)

**Pembahasan:** Dari beranda, pengguna dapat melihat akun aktif dan beberapa tindakan dasar wallet. Tombol-tombol ini adalah antarmuka untuk berinteraksi dengan aset, tetapi ketersediaan fungsi bergantung pada jaringan yang dipilih dan kondisi akun. Untuk praktikum, tujuan utama tahap ini adalah mengenali beranda sebelum memilih jaringan uji. Gambar tidak menunjukkan bahwa saldo sudah tersedia atau transaksi telah dikirim.

#### Gambar 7 — Memilih jaringan Sepolia

**Penjelasan gambar:** Daftar jaringan menampilkan pengaturan untuk mengaktifkan jaringan pengujian dan memilih Sepolia.

![Daftar jaringan Sepolia](images/7.png)

**Pembahasan:** Pengguna membuka pengelolaan jaringan, mengaktifkan tampilan jaringan uji bila diperlukan, lalu memilih Sepolia. Jaringan harus diperiksa sebelum meminta token atau mengirim transaksi karena saldo pada satu jaringan tidak otomatis tersedia di jaringan lainnya. Sepolia digunakan untuk eksperimen tanpa memakai ETH mainnet. Gambar ini memperlihatkan daftar jaringan dan opsi untuk menampilkan testnet.

#### Gambar 8 — Wallet pada jaringan Sepolia

**Penjelasan gambar:** Beranda MetaMask menunjukkan Sepolia sebagai jaringan aktif dan menampilkan saldo token uji.

![Wallet pada jaringan Sepolia](images/8.png)

**Pembahasan:** Setelah memilih Sepolia, wallet menampilkan saldo dan token untuk jaringan tersebut. Jika saldo masih nol, pengguna dapat meminta token uji dari faucet. Saldo SepoliaETH bukan ETH mainnet dan tidak memiliki nilai jual yang setara; token ini hanya untuk mencoba interaksi pada testnet. Memastikan nama jaringan aktif adalah pemeriksaan penting sebelum melanjutkan langkah berikutnya.

#### Gambar 9 — Memilih faucet Ethereum Sepolia

**Penjelasan gambar:** Halaman Chainlink Faucets menampilkan pilihan jaringan dan jenis token uji, termasuk Ethereum Sepolia.

![Memilih faucet Ethereum Sepolia](images/9.png)

**Pembahasan:** Pada faucet, pengguna memilih jaringan Ethereum Sepolia dan jenis token yang hendak diminta. Pastikan pilihan yang diambil adalah ETH Sepolia jika tujuan praktikum memerlukan token native untuk biaya transaksi, bukan token LINK. Faucet dapat menerapkan syarat, batas, atau ketersediaan tertentu. Langkah pemilihan jaringan yang sesuai menghindari permintaan token yang tidak relevan dengan praktikum.

#### Gambar 10 — Mengisi alamat wallet pada faucet

**Penjelasan gambar:** Form faucet meminta alamat wallet tujuan dan menyediakan tombol untuk melanjutkan koneksi.

![Form koneksi faucet](images/10.png)

**Pembahasan:** Alamat publik wallet dimasukkan sebagai tujuan penerimaan token. Sebelum mengirim permintaan, cocokkan alamat tujuan dengan akun yang sedang dipilih di MetaMask agar token tidak dikirim ke alamat lain. Alamat publik dapat digunakan untuk menerima aset, tetapi bukan pengganti password atau secret recovery phrase. Gambar ini menunjukkan pengisian alamat dan langkah untuk menghubungkan wallet dengan layanan faucet.

#### Gambar 11 — Memilih penyedia wallet

**Penjelasan gambar:** Halaman koneksi faucet menyediakan beberapa pilihan wallet, termasuk MetaMask.

![Memilih MetaMask sebagai wallet](images/11.png)

**Pembahasan:** Setelah menekan tombol koneksi, situs menampilkan pilihan penyedia wallet yang kompatibel. Pengguna memilih MetaMask untuk melanjutkan dengan akun yang telah dibuat. Koneksi ini memberi situs akses terbatas sesuai izin yang ditampilkan wallet; koneksi bukan izin untuk mengambil secret recovery phrase. Selalu pastikan domain yang meminta koneksi memang faucet yang sedang digunakan.

#### Gambar 12 — Menyetujui koneksi situs

**Penjelasan gambar:** Popup MetaMask menampilkan akun dan izin yang diminta situs sebelum koneksi disetujui.

![Persetujuan koneksi MetaMask](images/12.png)

**Pembahasan:** MetaMask meminta persetujuan pengguna sebelum membagikan informasi akun publik yang diperlukan situs. Periksa nama situs dan akun yang terpilih sebelum menekan tombol hubungkan. Koneksi wallet berbeda dari persetujuan transaksi: koneksi saja tidak semestinya memindahkan aset, tetapi permintaan tanda tangan atau transaksi berikutnya harus diperiksa secara terpisah. Jika situs atau permintaan terlihat tidak sesuai, batalkan proses.

#### Gambar 13 — Meminta token dari faucet

**Penjelasan gambar:** Layar Chainlink Faucets menampilkan alamat penerima dan tombol untuk meminta token.

![Permintaan token pada faucet](images/13.png)

**Pembahasan:** Setelah wallet terhubung, faucet menampilkan alamat tujuan dan pilihan token yang diminta. Pengguna sebaiknya memeriksa kembali jaringan, jumlah, dan alamat sebelum mengirim permintaan. Tombol untuk mendapatkan token akan memulai proses yang bergantung pada aturan faucet, seperti batas klaim atau syarat kelayakan. Token yang diminta tetap merupakan token testnet, bukan aset mainnet.

#### Gambar 14 — Meninjau permintaan tanda tangan

**Penjelasan gambar:** MetaMask menampilkan permintaan tanda tangan dari faucet beserta jaringan dan pesan yang akan ditandatangani.

![Permintaan tanda tangan MetaMask](images/14.png)

**Pembahasan:** Faucet dapat meminta tanda tangan untuk memverifikasi bahwa pengguna mengendalikan alamat wallet. Tinjau asal permintaan, jaringan, dan isi pesan sebelum mengonfirmasi; tanda tangan pesan berbeda dari transaksi yang mengirim token, tetapi tetap perlu dipahami sebelum disetujui. Jangan pernah mengonfirmasi permintaan yang tidak dikenali. Setelah persetujuan yang sesuai, pengguna kembali ke faucet untuk menyelesaikan klaim token.

#### Gambar 15 — Faucet alternatif Google Cloud Web3

**Penjelasan gambar:** Tangkapan layar memperlihatkan faucet Ethereum Sepolia dari Google Cloud Web3 sebagai alternatif penyedia token uji.

![Form Google Cloud Web3 Sepolia faucet](images/15.png)

**Pembahasan:** Gambar ini mendokumentasikan opsi faucet alternatif dan bukan kelanjutan halaman Chainlink Faucets pada gambar sebelumnya. Pada layanan alternatif, pengguna memilih jaringan Ethereum Sepolia dan mengisi alamat wallet penerima pada form yang disediakan. Periksa domain dan syarat layanan sebelum menggunakan faucet mana pun, karena layanan dapat berubah atau membatasi permintaan. Token dari faucet tersebut tetap hanya untuk pengujian di jaringan Sepolia.

#### Gambar 16 — Token Sepolia berhasil diterima

**Penjelasan gambar:** Halaman faucet alternatif menampilkan status transaksi selesai dan saldo SepoliaETH pada wallet.

![Token uji berhasil diterima](images/16.png)

**Pembahasan:** Status selesai dan saldo yang terlihat menunjukkan contoh bahwa token uji telah dikirim ke akun pada Sepolia. Pengguna dapat memeriksa saldo di MetaMask dan, bila diperlukan, melihat transaksi melalui penjelajah blok yang sesuai dengan jaringan uji. Hasil ini tidak menunjukkan adanya ETH mainnet atau nilai uang sungguhan. Token tersebut dapat dipakai untuk eksperimen lanjutan, misalnya interaksi dengan smart contract di testnet.

### 4. Tugas 3: Istilah dan Peranti Pengembangan DApps

#### 4.1 Istilah dalam Ekosistem Web 3.0

1. **DApps (Decentralized Applications)**
   DApps adalah aplikasi yang sebagian fungsi utamanya berjalan di jaringan terdesentralisasi, umumnya melalui smart contract pada blockchain. Pengguna berinteraksi dengan aplikasi menggunakan wallet, sedangkan aturan transaksi dijalankan oleh kontrak. Antarmuka DApp masih dapat berupa situs web biasa, sehingga tidak semua bagian aplikasi otomatis terdesentralisasi.

2. **NFT (Non-Fungible Token)**
   NFT adalah token yang memiliki identitas unik sehingga satu token tidak dapat dipertukarkan begitu saja dengan token lain secara identik. NFT dapat digunakan untuk merepresentasikan koleksi digital, tiket, atau bukti keanggotaan. Kepemilikan NFT tercatat di blockchain, tetapi kepemilikan token tidak otomatis memberikan hak cipta atas gambar atau karya yang dirujuk; hak tersebut bergantung pada ketentuan pembuatnya.

3. **DEX (Decentralized Exchange)**
   DEX adalah protokol pertukaran aset digital yang menggunakan smart contract untuk menjalankan transaksi secara langsung dari wallet pengguna. Banyak DEX menggunakan kumpulan likuiditas (liquidity pool) dan mekanisme automated market maker, sementara sebagian lainnya menggunakan model berbeda. Pengguna biasanya tetap memegang kendali atas aset sebelum transaksi, tetapi perlu memperhatikan biaya jaringan, risiko smart contract, dan kemungkinan perubahan harga.

4. **Tokenisasi (Tokenization)**
   Tokenisasi adalah proses membuat representasi digital suatu aset, hak, atau utilitas dalam bentuk token pada blockchain. Token dapat dirancang fungible (setiap unit setara) atau non-fungible (unit memiliki identitas berbeda). Tokenisasi dapat memudahkan pencatatan dan pemindahan representasi tersebut, tetapi tidak dengan sendirinya menjamin keabsahan klaim atas aset di dunia nyata; hal itu memerlukan aturan dan mekanisme hukum yang sesuai.

5. **Stablecoin**
   Stablecoin adalah token yang dirancang agar nilainya relatif stabil terhadap acuan tertentu, misalnya mata uang fiat atau aset lain. Mekanisme penjagaan nilainya dapat menggunakan cadangan aset, jaminan kripto, atau mekanisme algoritmik. Stablecoin dapat digunakan untuk pembayaran dan perdagangan, tetapi tetap memiliki risiko seperti kecukupan cadangan, likuiditas, risiko penerbit, dan kegagalan mekanisme stabilisasi.

#### 4.2 Peranti Pengembangan DApps di Ethereum

Untuk mengembangkan DApps di Ethereum, peranti yang dipilih adalah **Hardhat** sebagai lingkungan pengembangan smart contract, **Solidity** sebagai bahasa pemrograman kontrak, dan **Ethers.js** sebagai pustaka untuk menghubungkan kode aplikasi dengan jaringan Ethereum. Ketiganya memiliki fungsi berbeda: Solidity menuliskan aturan kontrak, Hardhat mengompilasi serta menguji dan men-deploy kontrak, sedangkan Ethers.js membantu skrip atau antarmuka aplikasi berkomunikasi dengan kontrak dan wallet.

Hardhat dipilih karena menyediakan alur kerja yang sesuai untuk belajar maupun membangun proyek: kontrak dapat dikompilasi, diuji dengan skrip otomatis, dijalankan pada jaringan lokal untuk simulasi, lalu di-deploy ke testnet seperti Sepolia. Dengan menguji di jaringan lokal dan testnet lebih dahulu, kesalahan logika dapat ditemukan sebelum kontrak digunakan pada jaringan utama yang transaksinya melibatkan aset bernilai. Skrip pengujian dan deployment juga dapat ditulis dalam JavaScript atau TypeScript, sehingga kode aplikasi dan perkakas pengembangan dapat menggunakan ekosistem yang sama.

Perangkat pendukung yang diperlukan mencakup **Node.js dan npm** untuk menjalankan proyek serta mengelola dependensi, editor seperti **Visual Studio Code** untuk menulis Solidity dan JavaScript/TypeScript, dan wallet seperti **MetaMask** untuk menandatangani transaksi deployment atau berinteraksi dengan DApp. Sepolia dapat digunakan sebagai testnet, sedangkan token uji dari faucet diperlukan untuk membayar gas selama pengujian. Token uji tidak memiliki nilai seperti ETH mainnet dan tidak boleh dianggap sebagai dana sungguhan.

Secara ringkas, alur kerjanya adalah menulis kontrak Solidity, mengompilasi dan menjalankan pengujian melalui Hardhat, memperbaiki kesalahan yang ditemukan, melakukan deployment uji ke Sepolia, lalu menghubungkan antarmuka DApp melalui Ethers.js dan wallet. Hardhat bukan satu-satunya pilihan—misalnya, Remix cocok untuk eksperimen cepat melalui browser—namun Hardhat dipilih karena mendukung proyek yang lebih terstruktur, pengujian otomatis, dan skrip deployment yang dapat diulang. Kontrak yang akan digunakan secara nyata tetap perlu ditinjau dan diuji dengan teliti karena kesalahan smart contract dapat berdampak langsung pada aset pengguna.

## Kesimpulan

Praktikum ini menunjukkan hubungan antara sistem terdesentralisasi, blockchain, dan Web 3.0. Sistem terdesentralisasi merupakan konsep pembagian kontrol, blockchain adalah salah satu teknologi untuk mewujudkannya, sedangkan Web 3.0 merupakan visi internet yang memberi pengguna kontrol lebih besar atas identitas dan aset digital. Percobaan SHA-256 memperlihatkan bahwa data dapat diringkas menjadi hash yang konsisten untuk masukan yang sama dan berubah ketika masukannya berubah.

Implementasi Python memperlihatkan blok genesis, penyimpanan data, pembentukan hash, serta tautan `previous_hash` antarblok. Namun, program tersebut merupakan simulasi edukatif, bukan blockchain terdistribusi yang lengkap karena belum memiliki jaringan node, konsensus, validasi transaksi, tanda tangan digital, maupun mekanisme mining. Praktik MetaMask dan Sepolia melengkapi pemahaman dengan pengalaman menggunakan wallet dan faucet untuk memperoleh token uji. Keamanan akun tetap menjadi tanggung jawab pengguna, terutama menjaga secret recovery phrase dan memeriksa jaringan serta permintaan sebelum menyetujuinya.