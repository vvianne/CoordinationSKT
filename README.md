# Tugas Koordinasi SKT

Nama: Vincentia Melody Vivianne
NIM: 235150201111047

## Lab 1 – Simulasi Lamport Clock

1. Jalankan kode lab1_lamport.py, amati output
![image](https://hackmd.io/_uploads/rJyYJYDp-l.png)

2. Gambar diagram event timeline P1, P2, P3 dengan timestamp-nya
![image](https://hackmd.io/_uploads/H11OjtPT-l.png)

3. Jawab 4 pertanyaan di slide berikutnya secara tertulis
- Apakah t(SEND) selalu lebih kecil dari t(RECV)? Mengapa?
Ya, nilai $t(SEND)$ akan selalu lebih kecil dari $t(RECV)$. Hal ini terbukti dari hasil simulasi, sebagai contoh saat P1 mengirim pesan hello pada nilai $t=2$, P2 menerima pesan tersebut dan memperbarui jam logisnya menjadi $t=3$. Peningkatan ini didasari oleh aturan pembaruan algoritma Lamport Clock, yaitu $C_{recv} = \max(C_{lokal}, t_{send}) + 1$. Mekanisme matematis ini secara mutlak menjamin bahwa setiap kejadian penerimaan pesan pasti memiliki nilai timestamp yang secara ketat lebih besar daripada timestamp pengirimannya, sehingga sistem dapat menjaga konsistensi urutan waktu logis lintas proses.

- Apakah bisa disimpulkan P1.start terjadi sebelum P3.done?
Ya, dapat disimpulkan secara pasti bahwa kejadian P1.start terjadi mendahului kejadian P3.done. Kesimpulan valid ini ditarik bukan semata-mata karena perbandingan nilai timestamp akhir (di mana $t=8$ untuk P3.done lebih besar dari $t=1$ untuk P1.start), melainkan karena adanya lintasan komunikasi yang menghubungkan kedua kejadian tersebut secara berurutan. Meskipun P1 dan P3 tidak bertukar pesan secara langsung, keberadaan proses P2 bertindak sebagai perantara yang meneruskan pesan, sehingga membentuk keterkaitan kausalitas yang utuh dari awal eksekusi program hingga akhir.

- Jelaskan dengan relasi happened-before!
Menganalisis sistem menggunakan relasi happened-before ($\rightarrow$), keterkaitan antar kejadian tersebut membentuk sebuah rantai kausalitas yang bersifat transitif. Rantai kejadian ini diinisiasi oleh proses internal P1 yakni P1.start $\rightarrow$ P1.send('hello'), yang secara kausal memicu penerimaan di P2 sehingga berlaku P1.send('hello') $\rightarrow$ P2.recv('hello'). Transisi berlanjut di dalam P2 melalui urutan P2.recv('hello') $\rightarrow$ P2.send('data'), yang pesan transmisinya diteruskan ke P3 membentuk relasi P2.send('data') $\rightarrow$ P3.recv('data'), dan finalisasi terjadi pada P3.recv('data') $\rightarrow$ P3.done. Mengikuti aksioma transitivitas pada relasi happened-before (jika $a \rightarrow b$ dan $b \rightarrow c$, maka $a \rightarrow c$), keseluruhan rantai operasi logis tersebut membuktikan secara definitif bahwa P1.start $\rightarrow$ P3.done.

- Jika P2 crash setelah mengirim 'ack' ke P1 tapi sebelum 'data' ke P3 — apa yang terjadi pada clock P3?
Modifikasi kode: ganti LamportClock dengan VectorClock. Tunjukkan hasilnya!
![image](https://hackmd.io/_uploads/H1lHWKDT-g.png)

4. Tambahkan proses P4, kirim pesan dari P3 ke P4 — catat hasilnya
![image](https://hackmd.io/_uploads/BytDeYwTZl.png)

## Lab 2 – ZooKeeper CLI Praktikum
1. Jalankan ZooKeeper via Docker, masuk ke zkCli.sh
![image](https://hackmd.io/_uploads/BkchGYD6-l.png)
![image](https://hackmd.io/_uploads/r1asGtDaWl.png)

2. Buat ZNode /mahasiswa/[NIM], isi dengan nama Anda
![image](https://hackmd.io/_uploads/B14iNFwpWe.png)

3. Buka 2 terminal: satu watch /mahasiswa/[NIM], satu lagi ubah nilainya — screenshot notifikasi!
![image](https://hackmd.io/_uploads/rJ3i4FwpWx.png)

4. Buat ephemeral node, lalu tutup koneksi. Buktikan node hilang!
![image](https://hackmd.io/_uploads/r1o9rYD6Zx.png)
![image](https://hackmd.io/_uploads/rySoBKPpZl.png)


## Lab 2 – ZooKeeper: Distributed Lock (Tugas Inti)

1. Jalankan kode di atas, amati urutan output — apakah hanya 1 worker di CR?
![image](https://hackmd.io/_uploads/Hymq8KDabx.png)
Berdasarkan hasil observasi pada output, hanya ada satu worker yang berada di dalam Critical Region (CR) pada satu waktu. Walaupun ketiga worker (Worker-0, Worker-1, dan Worker-2) mencoba acquire lock secara nyaris bersamaan pada awal eksekusi, mekanisme dari ZooKeeper menjamin akses diberikan secara eksklusif dan bergantian. Ini terlihat jelas dari urutan log program, di mana setiap kali sebuah worker berhasil masuk ke CR maka selalu diselesaikan prosesnya dan melakukan release lock terlebih dahulu sebelum worker lain dalam queue diizinkan untuk memperoleh lock tersebut.

2. Ubah jumlah worker menjadi 5. Apakah urutan selalu sama? Mengapa?
![image](https://hackmd.io/_uploads/HymUwtvaZx.png)
Urutan worker yang berhasil mendapatkan lock tidak selalu sama. Berdasarkan output, urutan worker yang masuk ke dalam Critical Region adalah Worker-1, Worker-0, Worker-4, Worker-2, dan terakhir Worker-3. Ini terjadi karena thread scheduling yang bersifat non-deterministic. Meskipun ZooKeeper menerapkan First-In-First-Out (FIFO) dalam memberikan lock berdasarkan waktu kedatangan request, tidak dapat diprediksi thread mana yang akan dieksekusi lebih dulu oleh prosesor dan berhasil mengirimkan paket request ke server paling awal.

3. Simulasikan worker yang crash di tengah critical section (tambahkan raise Exception di dalam with lock). Apa yang terjadi pada worker lain?
![image](https://hackmd.io/_uploads/H1Ox_YPTZx.png)
Berdasarkan output, ketika sebuah worker (Worker-1) mengalami crash di tengah Critical Region, worker lainnya sama sekali tidak terpengaruh dan sistem terhindar dari kondisi deadlock. Dapat dilihat bahwa Worker-3, Worker-4, dan Worker-0 tetap berhasil memperoleh lock secara bergantian setelah crash. Ini terjadi karena implementasi lock pada ZooKeeper memanfaatkan ephemeral node yaitu ketika suatu proses gagal atau terputus, node pengunci milik proses tersebut secara otomatis dihapus oleh server, yang kemudian memberikan akses kepada worker di queue berikutnya.

4. Ganti Lock dengan implementasi manual menggunakan ephemeral sequential node.
Hint: gunakan pola /lock/node- + cek sibling terkecil
![image](https://hackmd.io/_uploads/BJ1auKP6Wg.png)
Berdasarkan output, node terlihat berhasil menciptakan mekanisme queue yang terurut. Output memperlihatkan bahwa setiap worker memperoleh akses ke Critical Region secara bergiliran berdasarkan urutan nomor identitas node yang di-generate otomatis oleh ZooKeeper.

## Lab 3 – Observasi Raft Consensus
1. Buka browser ke https://raft.github.io/
![image](https://hackmd.io/_uploads/HJQLjaDTZx.png)

2. Tunggu hingga leader terpilih — catat berapa lama (term berapa?)
![image](https://hackmd.io/_uploads/r1otipDaWe.png)
![image](https://hackmd.io/_uploads/SyjooTvpZg.png)
Berdasarkan hasil observasi simulasi, Server 5 berhasil mencapai konsensus dan terpilih sebagai Leader pada term ke-2.

3. Klik Stop pada leader → amati re-election. Screenshot!
![image](https://hackmd.io/_uploads/HJV06aPTWl.png)
![image](https://hackmd.io/_uploads/SJRbApDpbx.png)
![image](https://hackmd.io/_uploads/BJMQCpva-l.png)
Ketika operasional Server 5 dihentikan, sistem langsung memicu proses re-election yang berujung pada terpilihnya Server 4 sebagai Leader baru untuk term ke-3.

4. Kirim beberapa log entry via tombol Request — amati replikasi ke follower
![image](https://hackmd.io/_uploads/ryH0ATwp-g.png)
![image](https://hackmd.io/_uploads/BJogkCw6-g.png)
![image](https://hackmd.io/_uploads/rJH4kRw6-l.png)
Proses replikasi terjadi ketika Leader mendistribusikan log entry baru yang berstatus uncommitted kepada para follower memanfaatkan pesan AppendEntries pada interval heartbeat. Log tersebut baru akan berstatus committed secara permanen di seluruh sistem setelah Leader berhasil mengkonfirmasi penerimaan dari mayoritas server.

5. Aktifkan Network Partition → apa yang terjadi pada minority partition?
![image](https://hackmd.io/_uploads/ByZXW0Dabe.png)
![image](https://hackmd.io/_uploads/rk1r-RDpZe.png)
Pada minority partition, server akan terputus dari Leader sehingga tidak lagi menerima heartbeat. Ini memicu timeout yang menyebabkan mereka terus-menerus memulai Leader Election dan menaikkan angka Term. Namun, karena jumlah mereka tidak mencapai syarat mayoritas, pemilihan tersebut akan selalu gagal dan minority partition akan terjebak dalam siklus election tanpa akhir. Ketika network partition usai atau terjadi timeout yang menyebabkan suatu node memiliki angka term lebih tinggi, Raft memaksa Leader lama untuk otomatis turun jabatan menjadi Follower. Otoritas dan nilai term seluruh server kemudian disinkronkan mengikuti angka term tertinggi.

### Pertanyaan
1. Pada saat re-election, apakah node dengan log yang lebih pendek bisa jadi leader? Mengapa?
Tidak, node dengan log yang lebih pendek tidak bisa menjadi Leader. Algoritma Raft menerapkan aturan Election Restriction yang mensyaratkan seorang kandidat untuk memiliki log yang setidaknya sama dengan mayoritas server lain agar bisa mendapatkan vote. Ini untuk menjamin bahwa Leader yang baru pasti memiliki seluruh entry yang sudah di-commit sebelumnya, sehingga mencegah terjadinya kehilangan atau inkonsistensi data.

2. Berapa minimum server yang harus aktif agar sistem tetap berfungsi (dari 5 server)?
Minimum server yang harus aktif untuk menjaga ketersediaan sistem adalah 3 server. Algoritma Raft beroperasi berdasarkan prinsip mayoritas dengan keputusan hanya sah jika disetujui oleh lebih dari separuh total server yang ada di dalam klaster ($N/2 + 1$).

3. Apa yang terjadi pada entry yang belum commit saat leader crash?
Log entry yang berstatus uncommitted saat Leader lama mengalami crash kemungkinan besar akan di-overwrite. Ketika Leader baru mengambil alih sistem, Raft mewajibkan seluruh Follower untuk menduplikasi log secara presisi mengikuti log milik Leader baru, sehingga entry-entry lama yang belum sempat direplikasi ke mayoritas node akan dibuang untuk menjaga konsistensi state mesin.

4. Bandingkan dengan ZooKeeper: siapa yang handle write saat leader down?
Dalam ZooKeeper, tidak ada node satupun yang dapat meng-handle request write ketika Leader sedang down. Selama fase kekosongan Leader tersebut, semua operasi modifikasi data akan diblokir atau dihentikan sementara hingga proses Leader Election selesai dan klaster berhasil memilih serta menetapkan Leader baru.

## Lab 3 – etcd sebagai Raft-based KV Store

1. Tambahkan watcher untuk key /config/timeout secara paralel. 
![image](https://hackmd.io/_uploads/rkxeEaCvpZe.png)

2. Implementasikan leader election dengan 2 node berbeda — siapa yang menang jika keduanya campaign bersamaan? 
![image](https://hackmd.io/_uploads/BJsBaAwa-g.png)

3. Catat output dan jelaskan mengapa hasilnya deterministik atau tidak.
![image](https://hackmd.io/_uploads/Hysr0AD6-g.png)
Output menunjukkan bahwa kedua watcher beroperasi secara paralel dan berhasil menangkap setiap event put pada key /config/threshold dan /config/timeout secara real-time. Pada sesi Leader Election, implementasi terbukti menciptakan sistem antrean yang teratur dengan Node-2 dan Node-1 melakukan campaign, di mana Node-2 berhasil memenangkan posisi leader terlebih dahulu. Setelah Node-2 menyelesaikan tugasnya dan melepaskan jabatan, Node-1 yang sebelumnya berstatus menunggu langsung secara otomatis mengambil alih posisi leader tersebut.

## Lab 4 – Vector Clock: Implementasi & Analisis
1. Jalankan kode, verifikasi output a → b = True
![image](https://hackmd.io/_uploads/B1DkykOaZx.png)
Berdasarkan output terminal, a -> b terverifikasi bernilai True karena seluruh elemen timestamp pada ts_a lebih kecil atau sama dengan nilai pada ts_b (P1: 1<=1, P2: 0<4, P3: 0<=0). Sehingga event a pasti terjadi lebih dulu dari event b.

2. Buat skenario di mana dua event concurrent (tidak ada yang precede yang lain) — tunjukkan dengan concurrent()
![image](https://hackmd.io/_uploads/rJpjleKpWe.png)
Fungsi concurrent() memvalidasi nilai True karena vector clock dari ts_lokal_p2 dan ts_lokal_p3 tidak saling mendominasi keseluruhan indeks satu sama lain.

3. Bandingkan: apakah Lamport Clock bisa mendeteksi concurrency yang sama?
Lamport Clock tidak dapat digunakan untuk mendeteksi kejadian yang bersifat concurrent secara pasti seperti Vector Clock. Ini dikarenakan nilai timestamp skalar pada Lamport Clock hanya menjamin urutan waktu secara sepihak jika $L(a) < L(b)$. Sehingga tidak bisa dibedakan apakah kejadian $a$ benar-benar mendahului $b$.

4. Tambah proses P3 yang mengirim pesan ke P1 secara bersamaan dengan P2 — gambar diagram vector clock-nya
![image](https://hackmd.io/_uploads/r1kEMeK6bx.png)
![image](https://hackmd.io/_uploads/HJ5afxF6-e.png)
Vector clock P1 berakhir di angka {'P1': 2, 'P2': 1, 'P3': 1} karena ia telah menggabungkan nilai maksimal dari dua pesan concurrent oleh P2 dan P3, lalu melakukan increment.