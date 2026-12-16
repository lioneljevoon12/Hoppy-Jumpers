# LAPORAN TUGAS AKHIR SEMESTER (UAS)
## PENGEMBANGAN GAME BERBASIS PYGAME DENGAN PENERAPAN OBJECT-ORIENTED PROGRAMMING (OOP)
### "HOPPY JUMPERS: THE ARCADE SUMMIT" (HORIZONTAL LANDSCAPE WIDESCREEN)

---

## 1. DESKRIPSI & LATAR BELAKANG PROYEK

**Hoppy Jumpers** adalah game *horizontal arcade platformer* 2D dalam rasio layar lebar lanskap 16:9 (**1280 x 720 piksel**) yang dikembangkan menggunakan **Python** dan pustaka **Pygame**. Game ini memanfaatkan 100% paket aset grafis resmi **Kenney Jumper Pack** serta tipografi bawaan **Balsamiq Sans**.

Game mengusung mekanik *pure arcade platformer*:
* Pemain mengendalikan karakter kelinci secara manual dengan lompatan taktis (*manual jump*, *variable jump height*, *coyote time*, dan *jump buffering*).
* Melompat di atas pegas (*Spring Platform*) melontarkan kelinci tinggi ke udara disertai ledakan serpihan tanah (*dirt particles*) dan asap persis seperti pada gambar preview resmi.
* Mengumpulkan power-up lengkap: **Sayap (*Wings*)** untuk *double-jump* dan melayang, **Roket (*Jetpack*)** untuk terbang supersonik dengan semburan api dan asap, **Perisai Gelembung (*Bubble Shield*)** untuk menyerap benturan musuh, **Wortel Emas (*Gold Carrot*)** untuk kekebalan super, dan **Kelinci Ekstra (*Extra Life Bunny*)** untuk nyawa tambahan.
* Dilengkapi menu **Pilih Level (*Stage Select*)** sehingga pemain dapat langsung memainkan Level 1 (Grassland), Level 2 (Desert Dunes), atau Level 3 (Snow & Sky Peak) secara bebas.
* Jatuh ke dalam jurang (*pit*) secara nyata mengurangi 1 nyawa pemain dan mengembalikan posisi ke *checkpoint* aman terdekat.

---

## 2. SPESIFIKASI 3 STAGE LANDSCAPE BERTEMA

| Stage | Tema | Pijakan Utama | Musuh & Rintangan Lengkap | Power-Up & Collectibles |
|---|---|---|---|---|
| **Level 1** | **Grassland (Mudah)** | `ground_grass`, jamur merah/cokelat, rumput | `spikeMan` (walker), `flyMan` (helikopter), `springMan` (musuh pegas), `wingMan` (burung), `spikeBall` | **Sayap**, **Roket**, **Perisai**, **Wortel Emas**, **Nyawa Ekstra**, Koin Emas/Perak/Perunggu |
| **Level 2** | **Desert Dunes (Menengah)** | `ground_sand`, kaktus gurun, rumput kering | `spikeBall` (bola duri), `springMan` (pegas), `spikeMan`, `flyMan`, `wingMan`, `sun` | **Sayap**, **Roket**, **Perisai**, **Wortel Emas**, **Nyawa Ekstra**, Platform Bergerak |
| **Level 3** | **Snow & Sky Peak (Puncak)** | `ground_snow`, es retak runtuh, stalaktit es | `cloud` (awan petir badai), `wingMan`, `flyMan`, `springMan`, `spikeBall`, `spikeMan` | **Supersonic Jetpack**, **Sayap**, **Perisai**, **Wortel Emas**, **Nyawa Ekstra**, Portal Kemenangan |

---

## 3. PENERAPAN KONSEP OBJECT-ORIENTED PROGRAMMING (OOP)

### A. Inheritance (Pewarisan)
* **Parent Class `GameObject`**: Membungkus logika koordinat vektor `pos`, `vel`, `acc`, caching aset sprite `load_image()`, dan transformasi koordinat kamera 2D (`draw(surface, camera_x, camera_y)`).
* Seluruh elemen game (`Player`, hierarki `Platform`, hierarki `Enemy`, dan hierarki `Item`) mewarisi kelas `GameObject`.

### B. Polymorphism (Polimorfisme)
* **Method `update(dt)` pada hierarki Enemy**:
  * `WalkerEnemy`: Patroli horizontal di batas platform.
  * `FlyerEnemy`: Melayang dengan sayap berosilasi sinusoida.
  * `HelicopterFlyer`: Melayang vertikal dengan putaran baling-baling.
  * `SpringEnemy`: Memantul ritmis dengan kurva pegas parabola.
  * `SpikeBallEnemy`: Menggelinding di permukaan tanah.
  * `CloudHazard`: Mengapung dan menembakkan sambaran petir (`lighting_yellow.png` / `lighting_blue.png`) ke bawah.
* **Method `on_player_land()` pada hierarki Platform**:
  * `Platform` biasa: Pemain menapak aman di atas pijakan.
  * `SpringPlatform`: Mengompresi pegas (`spring_in` $\rightarrow$ `spring_out`), melontarkan pemain ke angkasa, dan memicu semburan partikel tanah/asap.
  * `BrokenPlatform`: Platform bergetar lalu runtuh dan jatuh bebas ke bawah.
  * `MovingPlatform`: Menggerakkan pijakan dan membawa serta pemain yang berdiri di atasnya.
* **Method `apply()` pada hierarki Item**:
  * `Coin`: Mengumpulkan koin sesuai tier (Gold: 100 poin, Silver: 50 poin, Bronze: 25 poin).
  * `Carrot`: Memulihkan 1 nyawa dan 200 poin.
  * `GoldCarrot`: Memulihkan seluruh nyawa penuh, 1000 poin, dan 6 detik kekebalan super.
  * `WingsItem`: Memberikan kemampuan *double-jump* dan kepakan sayap melayang.
  * `JetpackItem`: Mengaktifkan mode terbang roket dengan semburan api dan asap.
  * `BubbleItem`: Membungkus pemain dalam gelembung pelindung 1-hit shield.
  * `ExtraLifeItem`: Memberikan +1 nyawa ekstra dan 500 poin.
  * `Portal`: Membuka jalan menuju level berikutnya / kemenangan.

### C. Encapsulation (Enkapsulasi)
* Diterapkan pada kelas `Player` di [`player.py`](file:///c:/Projects/Hoppy%20Jumpers/source-code/entities/player.py) menggunakan atribut private:
  * `self.__nyawa`
  * `self.__skor`
  * `self.__koin`
  * `self.__carrots`
  * `self.__karakter`
* Properti dilindungi oleh getter dan setter `@property` dengan pengecekan batas nilai valid (contoh: `nyawa` tidak boleh melebihi `MAX_LIVES` atau di bawah 0).

---

## 4. INTEGRASI 100% ASSET PARTIKEL KENNEY (`core/particles.py`)

Seluruh 14 file partikel PNG yang terdapat pada direktori aset digunakan secara aktif di dalam permainan:
1. `flame.png`: Semburan lidah api dari nosel pendorong jetpack.
2. `smoke.png`: Asap pendorong jetpack dan letupan pegas pelontar.
3. `particle_brown.png`, `particle_darkBrown.png`, `particle_beige.png`: Bongkahan tanah dan batu yang meledak keluar saat kelinci dilontarkan pegas (persis gambar preview Kenney).
4. `particle_grey.png`, `particle_darkGrey.png`: Serpihan batu saat platform retak runtuh.
5. `particle_green.png`: Rontokan dedaunan rumput saat menyantap wortel.
6. `particle_blue.png`, `particle_pink.png`: Partikel bulu sayap berkilauan dan letupan gelembung pelindung.
7. `lighting_yellow.png`, `lighting_blue.png`: Sambaran petir dari awan badai.
8. `portal_yellowParticle.png`, `portal_orangeParticle.png`: Partikel pusaran pusaran portal tujuan akhir.

---

## 5. CARA MENJALANKAN & MENGUJI GAME

### Langkah Eksekusi
```bash
python source-code/main.py
```

### Kontrol Permainan
* **Gerak Kiri / Kanan**: Tombol `A` / `D` atau Panah `Kiri` / `Kanan`
* **Lompat Manual**: Tombol `SPASI`, `W`, atau Panah `Atas` (tahan untuk lompat tinggi, lepas untuk lompatan pendek)
* **Double Jump & Melayang**: Tekan `SPASI` lagi di udara saat memiliki Sayap (*Wings*)
* **Jeda Permainan**: Tombol `P` atau `ESC`
* **Ulangi Stage**: Tombol `R`
* **Menu Utama**: Tombol `M`
