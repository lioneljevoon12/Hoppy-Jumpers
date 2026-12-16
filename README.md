# Hoppy Jumpers 🐰🚀 (Horizontal Landscape Arcade Platformer)

Game 2D **Horizontal Landscape Arcade Platformer** (1280x720 Widescreen 16:9) berbasis **Python** dan **Pygame** menggunakan 100% aset grafis resmi **Kenney Jumper Pack** serta tipografi bawaan **Balsamiq Sans**. 

Game ini mengusung mekanik *pure arcade jumper*: kontrol manual penuh, lompatan taktis, pelontar pegas dengan ledakan partikel tanah/asap, roket jetpack, sayap double-jump, perisai gelembung, wortel emas, nyawa ekstra, beragam jenis musuh di semua level, serta menu **Pilih Level (*Stage Select*)**!

![Game Preview](assets/Preview.png)

---

## 🎮 Fitur Utama Permainan

1. **Rasio Lanskap Layar Lebar 16:9 (1280 x 720 Widescreen):**
   - Menghadirkan panggung platformer horizontal dengan sistem kamera pelacak 2D dan *4-layer parallax scrolling background*.
   - Rute stage panjang penuh variasi rintangan, jurang, dan formasi koin.

2. **Menu Pilih Level (*Stage Select*):**
   - Pemain dapat memilih dan memainkan langsung **Level 1 (Grassland)**, **Level 2 (Desert Dunes)**, atau **Level 3 (Snow & Sky Peak)** kapan saja dari menu utama!

3. **Power-Up & Collectibles Lengkap di Setiap Level:**
   - 🪽 **Sayap (*Wings*):** Memberikan kemampuan *double-jump* di udara dan melayang perlahan (*fluttering glide*).
   - 🚀 **Roket (*Jetpack*):** Mengarungi langit dengan dorongan roket supersonik serta semburan lidah api dan asap nyata.
   - 🫧 **Perisai Gelembung (*Bubble Shield*):** Membungkus tubuh kelinci dalam gelembung pelindung yang menyerap 1 benturan musuh.
   - 🥕✨ **Wortel Emas (*Gold Carrot*):** Mengisi penuh seluruh nyawa, memberi bonus 1000 poin, dan mengaktifkan aura kebal super bintang.
   - 🐰 **Nyawa Ekstra (*Extra Life Bunny*):** Memberikan +1 nyawa tambahan dan 500 poin.
   - 🪙 **Koin Emas, Perak, & Perunggu:** Mengumpulkan poin skor bertingkat.

4. **Koleksi Musuh Lengkap:**
   - **Pejalan Duri (`spikeMan`)**: Berpatroli di platform (kepala berduri tidak bisa diinjak).
   - **Helikopter Kuning (`flyMan`)**: Melayang dengan baling-baling berputar.
   - **Burung Bersayap (`wingMan`)**: Mengepakkan sayap melintasi celah langit.
   - **Musuh Pegas (`springMan`)**: Melompat naik-turun secara ritmis.
   - **Bola Duri Gelinding (`spikeBall`)**: Menggelinding di tanah.
   - **Awan Badai (`cloud`)**: Menyambar petir kuning dan biru ke bawah.
   - **Matahari Animasi (`sun`)** dan kaktus/duri statis.

5. **100% Asset Partikel Kenney Digunakan (`core/particles.py`):**
   - Menggunakan seluruh file partikel PNG resmi: `flame.png`, `smoke.png`, `lighting_yellow.png`, `lighting_blue.png`, `particle_brown.png`, `particle_darkBrown.png`, `particle_beige.png`, `particle_green.png`, `particle_blue.png`, `particle_pink.png`, `particle_grey.png`, `particle_darkGrey.png`, `portal_yellowParticle.png`, dan `portal_orangeParticle.png`.

---

## 🕹️ Kontrol Permainan

| Tombol | Aksi |
|---|---|
| **A / D** atau **Panah Kiri / Kanan** | Berlari ke Kiri / Kanan |
| **SPASI / W / Panah Atas** | Melompat Manual (Tahan = Lompat Tinggi, Lepas = Lompat Pendek) |
| **SPASI di Udara (Saat Punya Sayap)** | *Double Jump* & Kepakan Melayang |
| **P / ESC** | Menjeda Permainan (*Pause*) |
| **R** | Ulangi Stage (*Restart*) |
| **M** | Kembali ke Menu Utama |
| **Klik Mouse** | Menekan Tombol Menu |

---

## 🚀 Cara Menjalankan Game

1. Pastikan modul `pygame` telah terpasang:
   ```bash
   pip install pygame
   ```

2. Jalankan game dari folder root:
   ```bash
   python source-code/main.py
   ```
   *(Atau masuk ke `cd source-code` lalu jalankan `python main.py`)*

---

## 📚 Dokumen Terkait
- [Class Diagram & Analisis OOP](docs/class_diagram.md)
- [Laporan Proyek UAS Lengkap](docs/laporan_uas.md)
