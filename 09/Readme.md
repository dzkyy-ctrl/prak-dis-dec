# Laporan Praktikum Modul 9

## Arsitektur Microservices untuk Sistem Terdistribusi: GraphQL dan gRPC

### Tujuan Praktikum

1. Memahami peran API dalam komunikasi antarkomponen pada sistem terdistribusi dan arsitektur microservices.
2. Membuat layanan GraphQL yang membaca data dari basis data SQLite dan mengaksesnya melalui query.
3. Membuat kontrak layanan gRPC menggunakan Protocol Buffers, menghasilkan kode stub, dan menyusun server serta client.
4. Membandingkan cara kerja GraphQL dan gRPC berdasarkan antarmuka, format data, dan pola komunikasi.

### Dasar Teori

**Microservices** adalah pendekatan perancangan aplikasi yang membagi sistem menjadi layanan-layanan kecil dengan tanggung jawab tertentu. Layanan dapat dikembangkan dan dijalankan secara terpisah, lalu berkomunikasi melalui antarmuka jaringan yang disepakati. Kontrak API yang jelas membantu layanan berbeda bahasa atau proses bertukar data tanpa harus mengetahui detail internal satu sama lain.

**GraphQL** adalah bahasa query dan runtime untuk API. Server menyediakan *schema* yang menjelaskan tipe data dan operasi yang tersedia; client memilih field yang diperlukan dalam satu query. Pada praktikum ini, Strawberry mendefinisikan schema GraphQL di Python, SQLModel membaca baris data dari SQLite, dan endpoint GraphQL menyajikan hasilnya melalui HTTP. GraphiQL dapat digunakan untuk mengirim query dari browser, sedangkan pustaka `gql` digunakan oleh client Python.

**gRPC** adalah kerangka kerja komunikasi jarak jauh berbasis RPC. Kontrak layanan ditulis dalam berkas `.proto` menggunakan Protocol Buffers. Dari kontrak tersebut, `protoc` menghasilkan kode pesan dan stub yang dipakai server maupun client. Praktikum mendefinisikan operasi unary `GetSdm`: client mengirim satu `SdmRequest` berisi ID dan menerima satu `SdmResponse`. gRPC umumnya menggunakan HTTP/2 dan serialisasi biner Protocol Buffers; pada contoh lokal ini client memakai koneksi tanpa TLS (`insecure_channel`) ke port `50051`.

GraphQL dan gRPC sama-sama dapat menjadi antarmuka layanan, tetapi pola penggunaannya berbeda. GraphQL cocok ketika client perlu memilih bentuk data yang diminta dari schema, sedangkan gRPC cocok untuk komunikasi layanan-ke-layanan dengan kontrak prosedur dan tipe pesan yang eksplisit. Keduanya tidak otomatis membuat aplikasi menjadi microservices; pemisahan tanggung jawab layanan, pengelolaan data, deployment, keamanan, dan observabilitas tetap perlu dirancang.

### Pembahasan Praktikum

#### A. Persiapan dan Implementasi GraphQL SDM

1. Memeriksa versi Python yang tersedia

![Memeriksa versi Python dengan uv](images/1.png)

#### Pembahasan Gambar

Perintah `uv python list` menampilkan versi interpreter Python yang tersedia atau dapat diunduh. Langkah ini membantu memastikan bahwa lingkungan praktikum dapat menggunakan versi Python yang sesuai sebelum proyek dibuat. Pada rangkaian praktikum ini, versi 3.14 dipilih untuk lingkungan layanan GraphQL dan gRPC.

2. Membuat struktur direktori proyek

![Membuat direktori layanan dan percobaan menyalin basis data](images/2.png)

#### Pembahasan Gambar

Perintah pertama membuat direktori untuk server dan client GraphQL serta gRPC. Percobaan penyalinan basis data pada gambar belum berhasil karena masih menggunakan path contoh `/mnt/c/Users/NAMA/Downloads/`, sementara berkas tidak ditemukan pada lokasi tersebut. Pesan kesalahan ini menunjukkan pentingnya mengganti path contoh dengan lokasi berkas yang benar sebelum menjalankan perintah.

3. Menyalin basis data ke direktori layanan

![Menyalin basis data dan memeriksa hasilnya](images/3.png)

#### Pembahasan Gambar

Pada langkah ini path sumber diperbaiki dengan menunjuk ke basis data dari modul sebelumnya, kemudian berkas disalin ke direktori server GraphQL dan gRPC. Perintah `ls` berikutnya memperlihatkan `departemen-sdm.db` sudah ada pada kedua direktori. Kedua layanan selanjutnya dapat membaca dataset yang sama, sehingga contoh data dan sumber informasinya konsisten.

4. Mengaktifkan lingkungan dan memulai pemasangan paket GraphQL

![Mengaktifkan virtual environment dan memasang paket GraphQL](images/4.png)

#### Pembahasan Gambar

Terminal berpindah ke direktori server GraphQL dan mengaktifkan virtual environment melalui skrip aktivasi. Setelah itu, perintah `uv pip install` mulai memasang Strawberry GraphQL dan SQLModel. Tampilan proses unduhan pada gambar menunjukkan instalasi sedang berlangsung, sehingga langkah berikutnya perlu memastikan paket benar-benar selesai dipasang.

5. Berpindah ke direktori server GraphQL

![Berpindah ke direktori server GraphQL](images/5.png)

#### Pembahasan Gambar

Perintah `cd` mengarahkan terminal ke folder `src/graphql/server`, tempat kode server dan basis data GraphQL berada. Menjalankan perintah dari folder yang tepat penting karena alamat SQLite pada program menggunakan path relatif. Langkah ini juga memastikan virtual environment dan berkas proyek yang digunakan adalah milik layanan server GraphQL.

6. Menetapkan Python versi 3.14 untuk server GraphQL

![Menetapkan versi Python server GraphQL](images/6.png)

#### Pembahasan Gambar

Perintah `uv python pin 3.14` menetapkan versi Python proyek melalui berkas `.python-version`. Dengan pin versi ini, perintah `uv` berikutnya dapat memilih interpreter yang konsisten untuk membuat virtual environment. Penetapan versi juga membantu mengurangi perbedaan perilaku ketika praktikum dijalankan kembali pada lingkungan lain.

7. Membuat dan mengaktifkan virtual environment server GraphQL

![Membuat dan mengaktifkan virtual environment GraphQL](images/7.png)

#### Pembahasan Gambar

`uv venv` membuat lingkungan virtual lokal bernama `.venv` menggunakan interpreter Python 3.14. Terminal kemudian mengaktifkannya agar instalasi paket GraphQL tidak masuk ke Python global. Nama lingkungan yang muncul pada prompt menandakan perintah selanjutnya akan dijalankan di lingkungan terisolasi tersebut.

8. Menyelesaikan instalasi dependensi server GraphQL

![Hasil pemasangan Strawberry GraphQL dan SQLModel](images/8.png)

#### Pembahasan Gambar

Gambar memperlihatkan proses pemasangan paket berakhir dengan daftar dependensi yang terpasang, termasuk `strawberry-graphql` dan `sqlmodel`. Strawberry menyediakan fasilitas untuk membuat schema serta server GraphQL, sedangkan SQLModel membantu memetakan model dan mengakses SQLite. Keberhasilan instalasi ini menjadi prasyarat untuk menjalankan implementasi server pada langkah berikutnya.

9. Membuka halaman awal GraphiQL

![Halaman awal GraphiQL di browser](images/9.png)

#### Pembahasan Gambar

Browser menampilkan antarmuka GraphiQL pada endpoint lokal `/graphql`. Panel editor berisi petunjuk bawaan GraphiQL, sehingga gambar ini merekam tahap awal sebelum query praktikum dimasukkan. Antarmuka ini menyediakan editor, validasi query, dan panel hasil yang akan digunakan untuk menguji schema dari server.

10. Menulis server GraphQL untuk data SDM

![Kode model, resolver, dan schema GraphQL SDM](images/10.png)

#### Pembahasan Gambar

Kode mendefinisikan model `Sdm` dengan field `id`, `npp`, dan `nama`, lalu membuat koneksi ke basis data SQLite `departemen-sdm.db`. Fungsi `get_sdms` menjalankan `select(Sdm)` dan mengambil data, sementara resolver menghubungkan hasil tersebut ke field `sdms`. Schema Strawberry yang dibentuk dari kelas `Query` menjadi kontrak yang dapat diminta oleh GraphiQL maupun client lain.

11. Menjalankan server GraphQL

![Menjalankan server GraphQL dengan Strawberry](images/11.png)

#### Pembahasan Gambar

Perintah `strawberry dev graphql-server` memulai server pengembangan Strawberry dan menampilkan alamat endpoint GraphQL di port `8000`. Endpoint tersebut menjadi tujuan permintaan browser dan client Python. Server perlu tetap berjalan ketika pengujian dilakukan agar kedua client dapat memperoleh respons.

12. Menguji query SDM melalui GraphiQL

![Query GraphQL dan hasil data SDM di GraphiQL](images/12.png)

#### Pembahasan Gambar

Query meminta daftar `sdms` dengan field `id`, `npp`, dan `nama`, kemudian GraphiQL menampilkan respons di panel sebelah kanan. Hasil yang terlihat berisi beberapa record karyawan, sehingga resolver dapat membaca data dan mengembalikannya sesuai field yang diminta. Pengujian ini juga memperlihatkan bahwa client GraphQL menentukan field respons lewat query.

13. Berpindah ke direktori client GraphQL

![Berpindah ke direktori client GraphQL](images/13.png)

#### Pembahasan Gambar

Terminal berpindah dari direktori server ke `src/graphql/client` untuk menyiapkan program konsumen API secara terpisah. Pemisahan folder server dan client merepresentasikan dua komponen yang berkomunikasi melalui endpoint, bukan melalui pemanggilan fungsi Python secara langsung. Langkah ini menyiapkan lokasi bagi lingkungan virtual dan kode client.

14. Membuat virtual environment untuk client GraphQL

![Membuat virtual environment client GraphQL](images/14.png)

#### Pembahasan Gambar

Perintah `uv venv` membuat virtual environment baru di direktori client dan mengaktifkannya. Lingkungan terpisah memungkinkan client memiliki dependensi transport HTTP sendiri, tanpa bergantung pada paket yang dipasang di server. Prompt terminal menunjukkan aktivasi lingkungan client sebelum proses instalasi pustaka dilanjutkan.

15. Memasang pustaka client GraphQL

![Memasang gql dengan transport aiohttp](images/15.png)

#### Pembahasan Gambar

Perintah memasang `gql` dengan dukungan transport `aiohttp`, yang digunakan untuk mengirim request GraphQL melalui HTTP secara asinkron. Output mencantumkan paket utama beserta dependensi yang diperlukan. Dengan paket ini, program Python client dapat membangun query dan mengirimkannya ke endpoint server.

16. Menulis program client GraphQL

![Kode client GraphQL menggunakan gql](images/16.png)

#### Pembahasan Gambar

Program membuat `AIOHTTPTransport` menuju `http://localhost:8000/graphql`, mendefinisikan query `getSdms`, lalu menjalankan query di dalam sesi client asinkron. Field yang diminta sama dengan schema data SDM, yaitu `id`, `npp`, dan `nama`. Hasil eksekusi dicetak ke terminal agar interaksi client-server dapat diamati tanpa membuka GraphiQL.

17. Memeriksa berkas pada direktori client GraphQL

![Memeriksa berkas client GraphQL](images/17.png)

#### Pembahasan Gambar

Perintah `ls` memperlihatkan bahwa `graphql-client.py` tersedia di direktori client. Pemeriksaan sederhana ini memastikan berkas program yang dibuat pada langkah sebelumnya tersimpan pada folder yang benar. Selanjutnya program tersebut dapat dijalankan dari lingkungan virtual client yang sudah disiapkan.

18. Menjalankan client GraphQL

![Hasil eksekusi client GraphQL](images/18.png)

#### Pembahasan Gambar

Terminal menampilkan objek hasil query `sdms` yang mencakup tiga data karyawan beserta ID, NPP, dan nama. Hal ini membuktikan bahwa program client dapat terhubung ke server GraphQL yang aktif dan menerima respons. Hasilnya konsisten dengan pengujian melalui GraphiQL, meskipun format tampilan terminal berupa representasi objek Python.

#### B. Persiapan dan Implementasi gRPC SDM

19. Berpindah ke direktori server gRPC

![Berpindah ke direktori server gRPC](images/19.png)

#### Pembahasan Gambar

Terminal diarahkan ke `src/grpc/server` untuk menyiapkan layanan gRPC pada folder terpisah dari GraphQL. Folder ini menampung kontrak `.proto`, kode server, dan basis data lokal layanan. Memisahkan implementasi membantu memperjelas komponen yang berkomunikasi serta dependensi masing-masing.

20. Menetapkan Python versi 3.14 untuk server gRPC

![Menetapkan versi Python server gRPC](images/20.png)

#### Pembahasan Gambar

Perintah `uv python pin 3.14` menetapkan versi interpreter untuk proyek server gRPC. Konsistensi versi Python pada layanan GraphQL dan gRPC membuat lingkungan praktikum lebih mudah direproduksi. Berkas pin versi juga membantu `uv` menggunakan interpreter yang sesuai saat virtual environment dibuat.

21. Membuat dan mengaktifkan virtual environment server gRPC

![Membuat virtual environment server gRPC](images/21.png)

#### Pembahasan Gambar

`uv venv` membuat `.venv` untuk server gRPC, kemudian perintah aktivasi memasukkannya ke lingkungan shell saat ini. Paket yang dipasang setelah tahap ini akan terisolasi dari instalasi sistem dan proyek lain. Prompt `(server)` menunjukkan bahwa lingkungan virtual server telah aktif.

22. Memasang dependensi server gRPC

![Memasang grpcio, grpcio-tools, dan SQLModel](images/22.png)

#### Pembahasan Gambar

Server membutuhkan `grpcio` untuk menjalankan komunikasi gRPC, `grpcio-tools` untuk menghasilkan kode dari berkas `.proto`, dan `sqlmodel` untuk membaca data SQLite. Output menampilkan paket-paket tersebut telah dipasang bersama dependensi Protocol Buffers. Pemisahan dependensi ini dari client dilakukan agar tiap komponen memiliki kebutuhan runtime yang jelas.

23. Membuat kontrak layanan gRPC

![Mendefinisikan service.proto dan pesan gRPC](images/24.png)

#### Pembahasan Gambar

Berkas `service.proto` menetapkan sintaks proto3 dan package `mydb`, kemudian mendefinisikan pesan `SdmRequest` dengan field ID. Pesan `SdmResponse` membawa ID, NPP, dan nama, sedangkan service `SdmService` memiliki prosedur unary `GetSdm`. Kontrak ini menjadi sumber kesepakatan tipe data dan operasi bagi server maupun client.

24. Menyalin source proyek ke folder kerja

![Menyalin direktori src ke folder praktikum](images/25.png)

#### Pembahasan Gambar

Perintah pada gambar menyalin direktori `src` dari area kerja modul ke folder praktikum di dalam repository. Langkah ini menempatkan implementasi layanan di lokasi proyek yang sedang digunakan. Baris perintah yang terlihat menunjukkan proses penyalinan diminta, sementara hasilnya diverifikasi pada langkah daftar berkas berikutnya.

25. Memeriksa berkas server gRPC

![Memeriksa basis data dan berkas proto di server gRPC](images/26.png)

#### Pembahasan Gambar

Perintah `ls` menampilkan `departemen-sdm.db` dan `service.proto` di direktori server. Kedua berkas tersebut diperlukan: basis data menyimpan data yang akan disajikan, sementara proto menjelaskan format request dan response. Pemeriksaan ini membantu memastikan berkas penting sudah berada di lokasi tempat server akan dijalankan.

26. Menulis implementasi server gRPC

![Kode server gRPC untuk mencari SDM berdasarkan ID](images/27.png)

#### Pembahasan Gambar

Server mengimplementasikan `SdmServiceServicer` dan menjalankan query SQLModel berdasarkan `request.id`. Jika record ditemukan, server membentuk `SdmResponse` dari ID, NPP, dan nama; jika tidak, server mengirim status `NOT_FOUND` dan detail kesalahan. Fungsi `serve` mendaftarkan service ke server gRPC dan membuka port `50051` sebelum menunggu terminasi.

27. Memastikan isi kontrak gRPC

![Isi service.proto untuk operasi GetSdm](images/28.png)

#### Pembahasan Gambar

Gambar ini kembali memperlihatkan definisi pesan request dan response serta operasi `GetSdm` dalam `service.proto`. Pemeriksaan kontrak pada direktori server memastikan nama pesan, nomor field, dan signature prosedur sesuai dengan implementasi server. Kontrak yang sama nantinya digunakan untuk menghasilkan modul pesan dan stub yang dibutuhkan client.

28. Menghasilkan modul Python dari kontrak proto

![Menghasilkan stub gRPC dan menyalinnya ke client](images/29.png)

#### Pembahasan Gambar

Perintah `grpc_tools.protoc` membaca `service.proto` dan menghasilkan modul pesan Protocol Buffers serta modul stub gRPC. Perintah berikutnya menyalin proto dan kedua modul hasil generasi ke direktori client agar client menggunakan definisi yang sama. Tahap ini menghubungkan kontrak deklaratif dengan kelas-kelas Python yang digunakan saat runtime.

29. Berpindah ke direktori client gRPC

![Berpindah ke direktori client gRPC](images/30.png)

#### Pembahasan Gambar

Terminal berpindah ke folder `src/grpc/client`, tempat program pemanggil layanan akan dibuat dan dijalankan. Client dipisahkan dari server, tetapi tetap membawa modul proto dan stub yang dihasilkan. Dengan demikian, komunikasi dilakukan lewat channel jaringan sesuai kontrak, bukan dengan mengimpor kode implementasi server.

30. Menetapkan versi Python dan membuat virtual environment client

![Menyiapkan virtual environment client gRPC](images/31.png)

#### Pembahasan Gambar

Versi Python 3.14 dipin untuk direktori client, lalu `uv venv` membuat lingkungan virtual lokal. Prompt menunjukkan environment aktif sebelum dependensi client dipasang. Penyiapan ini menjaga runtime client tetap terisolasi dan selaras dengan versi Python yang digunakan dalam praktikum.

31. Memasang dependensi client gRPC

![Memasang grpcio dan grpcio-tools pada client](images/32.png)

#### Pembahasan Gambar

`grpcio` diperlukan client untuk membuka channel dan melakukan pemanggilan RPC, sementara `grpcio-tools` menyediakan dukungan tooling yang digunakan dalam proses kerja proto. Output menampilkan dependensi utama serta `protobuf` yang terpasang. Setelah tahap ini, client siap menggunakan stub hasil generasi yang telah disalin ke foldernya.

32. Memeriksa berkas proto dan stub pada client

![Memeriksa berkas proto dan modul stub client](images/33.png)

#### Pembahasan Gambar

Daftar berkas memperlihatkan `service.proto`, `service_pb2.py`, dan `service_pb2_grpc.py` berada di direktori client. Dua modul Python tersebut memuat tipe pesan dan stub service yang dihasilkan dari kontrak. Keberadaan berkas-berkas ini memastikan client dapat membangun request dan memanggil prosedur `GetSdm`.

33. Menulis program client gRPC

![Kode client gRPC untuk request yang ditemukan dan tidak ditemukan](images/34.png)

#### Pembahasan Gambar

Client membuka `insecure_channel` ke `localhost:50051`, membuat `SdmServiceStub`, lalu mengirim request `GetSdm` dengan ID 1. Kode juga mengirim request dengan ID 10000 untuk memperlihatkan penanganan ID yang tidak ditemukan melalui `grpc.RpcError`. Gambar menunjukkan kode yang disiapkan untuk kedua kondisi tersebut, bukan output eksekusi client.

#### C. Pemeriksaan Data dan Pengayaan GraphQL Mahasiswa

34. Memeriksa struktur basis data yang digunakan

![Memeriksa tabel dan contoh data SQLite](images/35.png)

#### Pembahasan Gambar

Skrip Python pada terminal membaca katalog SQLite untuk menampilkan definisi tabel dan beberapa baris data dari basis data modul sebelumnya. Hasil menunjukkan tabel `sdm` beserta contoh record karyawan, serta tabel `mahasiswa` dengan field seperti NIM, nama, semester, status aktif, dan IPK. Pemeriksaan ini membantu memahami struktur dataset dan menjadi dasar untuk contoh pengayaan GraphQL mahasiswa.

35. Menyalin basis data kampus dan mengaktifkan environment

![Menyalin kampus.db dan mengaktifkan environment GraphQL](images/36.png)

#### Pembahasan Gambar

Langkah ini membuat direktori tugas GraphQL, menyalin `kampus.db` dari modul sebelumnya, lalu mengaktifkan virtual environment server GraphQL. Basis data kampus menyediakan tabel mahasiswa yang akan diakses pada contoh berikutnya. Penggunaan environment yang telah memiliki Strawberry dan SQLModel menghindari kebutuhan memasang ulang paket server untuk pengayaan ini.

36. Membuat server GraphQL untuk data mahasiswa

![Kode server GraphQL untuk tabel mahasiswa](images/37.png)

#### Pembahasan Gambar

Model `Mahasiswa` mendefinisikan field seperti NIM, nama, semester, status aktif, dan IPK, kemudian koneksi diarahkan ke `kampus.db`. Resolver mengambil daftar mahasiswa dan mengeksposnya melalui field `mahasiswa` dalam schema Strawberry. Contoh ini menerapkan pola GraphQL yang sama seperti layanan SDM, tetapi menggunakan struktur dan dataset yang berbeda.

37. Menjalankan server GraphQL mahasiswa

![Menjalankan server GraphQL untuk data mahasiswa](images/38.png)

#### Pembahasan Gambar

Server pengembangan Strawberry dijalankan dan menampilkan endpoint lokal GraphQL pada port `8000`. Server ini menyediakan schema mahasiswa agar dapat diuji dengan GraphiQL maupun client Python. Seperti pada layanan SDM, server harus tetap aktif selama request dikirim.

38. Menguji query mahasiswa melalui GraphiQL

![Query dan hasil data mahasiswa di GraphiQL](images/39.png)

#### Pembahasan Gambar

Query GraphQL meminta field mahasiswa seperti ID, NIM, nama, semester, status aktif, dan IPK. Panel hasil memperlihatkan beberapa record dengan tipe nilai yang sesuai, termasuk boolean untuk `aktif` dan angka untuk `ipk`. Respons ini memperlihatkan bahwa resolver membaca data `kampus.db` dan GraphiQL dapat menampilkan hasilnya berdasarkan field yang diminta.

39. Menulis client GraphQL mahasiswa

![Kode client untuk query GraphQL mahasiswa](images/40.png)

#### Pembahasan Gambar

Kode client menggunakan `gql` dan transport `aiohttp` untuk mengirim query `getMahasiswa` ke endpoint lokal. Query meminta kumpulan field mahasiswa yang telah disediakan schema server, lalu mencetak respons setelah eksekusi asinkron selesai. Contoh ini memperlihatkan bahwa endpoint dapat dikonsumsi dari program Python, bukan hanya dari GraphiQL.

40. Menjalankan client GraphQL mahasiswa

![Hasil eksekusi client GraphQL mahasiswa](images/41.png)

#### Pembahasan Gambar

Output terminal menampilkan daftar mahasiswa beserta NIM, nama, semester, status aktif, dan IPK. Data hasil client sesuai dengan data yang diperlihatkan melalui GraphiQL, sehingga dua cara konsumsi API menunjukkan hasil yang sejalan. Tahap ini melengkapi pengayaan dengan alur dari schema dan server hingga pemanggilan oleh client Python.

### Kesimpulan

Praktikum Modul 9 memperlihatkan dua pendekatan untuk menyediakan API pada sistem terdistribusi. GraphQL menggunakan schema dan query yang memungkinkan client memilih field, dan implementasi praktikum berhasil membaca serta menampilkan data SDM melalui GraphiQL dan client Python. gRPC menggunakan kontrak `.proto`, kode stub hasil generasi, dan pemanggilan prosedur bertipe; kode server dan client disusun untuk mengambil data SDM berdasarkan ID serta menangani kondisi `NOT_FOUND`. GraphQL sesuai untuk kebutuhan pengambilan data yang bentuknya dapat dipilih client, sedangkan gRPC menyediakan kontrak RPC yang eksplisit untuk komunikasi layanan-ke-layanan. Dalam penerapan nyata, pemilihan protokol perlu mempertimbangkan kebutuhan client, performa, kompatibilitas kontrak, keamanan komunikasi, dan kemudahan operasional layanan.