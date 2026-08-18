# 👁 Terminal Eyes

**Terminalinizde yaşayan iki göz.** Fareyi *anında* takip eder, kırpar,
kaşlarını kaldırır, siz yazarken sizi izler.
Tek dosya, sıfır bağımlılık, Python 3.7+.

![alt text](assets/header_banner.png)

```bash
python eyes.py
```

> Windows Terminal, cmd.exe, PowerShell, macOS Terminal, iTerm2, GNOME Terminal,
> Alacritty, kitty, WezTerm, tmux, screen, SSH ve hatta ham Linux konsolu —
> hepsinde çalışır.

---

## İçindekiler

- [Neden bu?](#neden-bu)
- [Kurulum](#kurulum)
- [Hızlı başlangıç](#hızlı-başlangıç)
- [Ekran görüntüleri](#ekran-görüntüleri)
- [Göz tipleri](#göz-tipleri)
- [Canlı davranış](#canlı-davranış)
- [Çizim kipleri](#çizim-kipleri)
- [Tuşlar](#tuşlar)
- [Komut satırı seçenekleri](#komut-satırı-seçenekleri)
- [Ortam değişkenleri](#ortam-değişkenleri)
- [Terminal desteği](#terminal-desteği)
- [Nasıl çalışıyor](#nasıl-çalışıyor)
- [Performans](#performans)
- [Sorun giderme](#sorun-giderme)
- [Kendi göz tipini ekle](#kendi-göz-tipini-ekle)

---

## Neden bu?

| | |
|---|---|
| ⚡ **Anında tepki** | Fare kımıldadığı an göz oynar. Ortanca gecikme **~4,8 ms**. Sabit hızda dönen bir döngü yok; girdi geldiği an uyanan olay tabanlı bir mimari var. |
| 📦 **Sıfır bağımlılık** | Yalnızca standart kütüphane. `pip install` yok, sanal ortam yok. Dosyayı kopyala, çalıştır. |
| 🖥️ **Her terminal** | VT/ANSI yoksa Windows konsol API'sine düşer. Braille yoksa yarım bloğa, o da yoksa düz ASCII'ye düşer. Renk yoksa gri tonlarına düşer. |
| 👁 **11 göz tipi** | İnsan, baykuş, kedi, ejderha, anime, sevimli, retro piksel, robot, uzaylı, uykulu, öfkeli. |
| 🎨 **12 renk teması** | Her göz tipinin kendi varsayılan teması var; istediğiniz an değiştirebilirsiniz. |
| 🧮 **Çözünürlükten bağımsız** | Tüm şekil sabitleri normalize edilmiştir: 30 sütunluk pencerede de 200 sütunlukta da aynı göz. |
| 🔋 **Boşta neredeyse bedava** | Hiçbir şey değişmiyorsa saniyede 10 kareye iner, değişir değişmez tam hıza çıkar. |

---

## Kurulum

Yok. Cidden.

```bash
python eyes.py
```

Gereksinim: **Python 3.7+**. Windows'ta `py eyes.py` de olur.
Harici paket, derleme adımı veya yapılandırma dosyası gerekmez.

---

## Hızlı başlangıç

```bash
python eyes.py                        # otomatik: en iyi kip + en iyi boyut
python eyes.py --type cat --color amber
python eyes.py --type dragon --size big
python eyes.py --blocks               # cmd.exe / PowerShell için ideal
python eyes.py --ascii --no-color     # en uyumlu mod
python eyes.py --list-types           # tüm göz tiplerini listele
python eyes.py --diag                 # terminalinizin yeteneklerini ölç
```

Çıkış için **ESC** veya **Ctrl+C**. Program terminalinizi her koşulda
eski hâline getirir.

---

## Ekran görüntüleri

### Varsayılan görünüm — `human`, braille

![alt text](assets/header_banner.png)

### Dikey yerleşim — `--stack`, `cute`

![alt text](assets/stack.png)

### Tip listesi — `--list-types`

```
👁  eye types

  human    Realistic human eye  (default)
  owl      Owl: huge and round, wide iris
  cat      Cat: vertical slit pupil, almond sclera
  dragon   Dragon: tilted, thin slit, furious
  anime    Anime: big iris, double glint
  cute     Cute: enormous pupil, large glints
  pixel    Retro pixel: everything is square
  robot    Robot: boxy body, diaphragm ring
  alien    Alien: huge black almond
  sleepy   Sleepy: heavy upper lid
  angry    Angry: sharp almond, furrowed brow

  usage:  python eyes.py --type <name>
  press 't' while running to switch to the next type
```

---

## Göz tipleri

`--type <ad>` ile seçin, çalışırken **`t`** tuşuyla sıradakine geçin.
Her tipin kendi varsayılan renk teması vardır; rengi elle seçerseniz
tip değiştirdiğinizde seçiminiz korunur.

| Tip | Açıklama | Varsayılan tema |
|---|---|---|
| `human` *(varsayılan)* | Gerçekçi insan gözü | `green` |
| `owl` | Baykuş: kocaman yuvarlak, geniş iris | `amber` |
| `cat` | Kedi: dikey yarık bebek, badem sklera | `amber` |
| `dragon` | Ejderha: yatık, ince yarık, öfkeli | `fire` |
| `anime` | Anime: büyük iris, çift parlama | `blue` |
| `cute` | Sevimli: devasa bebek, iri parlamalar | `pink` |
| `pixel` | Retro piksel: her şey kare | `green` |
| `robot` | Robot: kutu gövde, diyafram halkası | `cyan` |
| `alien` | Uzaylı: kocaman siyah badem | `purple` |
| `sleepy` | Uykulu: ağır üst kapak | `hazel` |
| `angry` | Öfkeli: keskin badem, çatık kaş | `red` |

### Galeri

<details open>
<summary><b>human</b> — Gerçekçi insan gözü</summary>

![alt text](assets/header_banner.png)

</details>

<details>
<summary><b>owl</b> — Baykuş: kocaman yuvarlak, geniş iris</summary>

![alt text](assets/owl.png)

</details>

<details open>
<summary><b>cat</b> — Kedi: dikey yarık bebek, badem sklera</summary>

![alt text](assets/cat.png)

</details>

<details open>
<summary><b>dragon</b> — Ejderha: yatık, ince yarık, öfkeli</summary>

![alt text](assets/dragon.png)

</details>

<details>
<summary><b>anime</b> — Anime: büyük iris, çift parlama</summary>

![alt text](assets/anime.png)

</details>

<details>
<summary><b>cute</b> — Sevimli: devasa bebek, iri parlamalar</summary>

![alt text](assets/cute.png)

</details>

<details>
<summary><b>pixel</b> — Retro piksel: her şey kare</summary>

![alt text](assets/pixel.png)

</details>

<details>
<summary><b>robot</b> — Robot: kutu gövde, diyafram halkası</summary>

![alt text](assets/robot.png)

</details>

<details>
<summary><b>alien</b> — Uzaylı: kocaman siyah badem</summary>

![alt text](assets/alien.png)

</details>

<details>
<summary><b>sleepy</b> — Uykulu: ağır üst kapak</summary>

![alt text](assets/sleepy.png)

</details>

<details>
<summary><b>angry</b> — Öfkeli: keskin badem, çatık kaş</summary>

![alt text](assets/angry.png)

</details>

---

## Canlı davranış

Gözler donuk değil. Sürekli küçük kaymalar yapar, rastgele aralıklarla kırpar
(bazen çift kırpar), kapaklar ve kaşlar üstel yumuşatmayla hareket eder.

https://github.com/user-attachments/assets/9a1c28c6-fd37-4edf-af87-ddfcdb8f6786

Ayrıntılar:

- **Bakış takibi** — Fare varsa gözler fareye bakar. Fare olayları yoksa
  kendiliklerinden gezinirler. `--no-mouse` ile bunu kalıcı yapabilirsiniz.
- **Kırpma** — 2,2–6,5 saniyede bir, sinüs eğrisiyle yumuşak; %16 ihtimalle
  hemen ardından ikinci bir kırpma gelir.
- **Mikro titreşim** — Göz asla tam durmaz, bu yüzden canlı görünür.
  `--calm` ile azaltın, `--wild` ile artırın.
- **Kaşlar** — Kaldırma miktarı 0–1 arası *sürekli* bir değerdir ve alt-hücre
  çözünürlüğünde çizilir; kaş kademeli değil akıcı hareket eder.
- **Uykulu tipler** — `sleepy` gibi tiplerde kapak dinlenme hâlinde bile
  kısmen kapalıdır (`lid_rest`).

---

## Çizim kipleri

Üçü de aynı geometriyi kullanır; yalnızca bir hücreye kaç nokta sığdırıldığı
değişir. Bu yüzden kip değiştirmek gözün şeklini bozmaz, sadece detayını
azaltır veya artırır.

| Kip | Hücre başına | Karakterler | Ne zaman |
|---|---|---|---|
| `--braille` | 2×4 = 8 nokta | `⠀`–`⣿` | En detaylı. Windows Terminal ve modern Unix terminalleri |
| `--blocks` | 1×2 = 2 nokta | `▀ ▄ █` | cmd.exe / PowerShell — conhost yazı tipleri braille içermez |
| `--ascii` | 2×4, gri rampa | `` .:-=+*#%@ `` | Her yerde çalışır: ham Linux konsolu, `TERM=dumb`, boru hattı |

**Aynı göz, üç kipte:**

<table>
<tr>
<th>braille</th><th>blocks</th><th>ascii</th>
</tr>
<tr valign="top">
<td>

![alt text](assets/braille.png)

</td>
<td>

![alt text](assets/header_banner.png)

</td>
<td>

![alt text](assets/ascii.png)

</td>
</tr>
</table>

Kip seçimi otomatiktir: terminal braille destekliyorsa braille, yoksa blok,
o da yoksa ASCII. Çalışırken **`r`** tuşuyla elle dolaşabilirsiniz.

---

## Tuşlar

| Tuş | Etki |
|---|---|
| `q` / `e` | Sol / sağ kaşı kaldır |
| `w` | İki kaşı birden kaldır |
| `a` / `d` | Sol / sağ gözü kapat — açık bırak |
| `s` | İki gözü birden kapat |
| `space` | Hemen kırp |
| `t` | Sıradaki göz tipi |
| `c` | Sıradaki renk teması |
| `m` | Fare takibini aç / kapat |
| `r` | Sıradaki çizim kipi |
| `+` / `-` | Gözleri büyüt / küçült |
| `ESC` / `Ctrl+C` | Çıkış |

Fare tekerleği de gözleri büyütüp küçültür.

---

## Komut satırı seçenekleri

```
👁  TERMINAL EYES v2.0

  python eyes.py [options]

APPEARANCE
  --braille          Braille mode (2x4 dots per cell) - the most detailed
  --blocks           Half-block mode (block glyphs) - ideal for cmd/PowerShell
  --ascii            Plain ASCII mode - works absolutely everywhere
  --stack            Stack the eyes vertically
  --side             Place the eyes side by side (forced)
  --size N           Eye width (cells). auto|small|normal|big or a number
  --type <name>      Eye type: human owl cat dragon anime cute pixel
                     robot alien sleepy angry   (details: --list-types)
  --color [name]     Colored iris: green blue brown hazel amber cyan
                     purple pink red gray ice fire
  --no-color         Turn color off         --truecolor  force 24-bit color

BEHAVIOUR
  --fps N            Frame rate limit (default 60)
  --no-mouse         Mouse tracking off; the eyes wander on their own
  --calm | --wild    Gaze liveliness
  --no-alt           Do not use the alternate screen buffer

DIAGNOSTICS
  --list-types       List the eye types and exit
  --diag             Print terminal capabilities and exit
  --once             Draw a single frame and exit (for pipes / tests)
  --bench            Measure drawing speed and exit
  -h, --help         This help

KEYS
  q / e    raise left / right brow   (Windows console: hold the key)
  a / d    close left / right eye
  w        both brows                s   both eyes
  space    blink on purpose          c   change the color theme
  m        toggle mouse tracking     r   change mode (braille/blocks/ascii)
  t        switch to the next eye type
  +  /  -  make the eyes bigger / smaller
  Quit with ESC or Ctrl+C

EXAMPLES
  python eyes.py --type cat               # cat eye (vertical slit pupil)
  python eyes.py --type robot --blocks    # robot, ideal for legacy cmd
  python eyes.py --color amber            # amber iris
  python eyes.py --blocks --no-color      # safest for legacy cmd
  python eyes.py --ascii --no-mouse       # SSH / dumb terminal
```

---

## Ortam değişkenleri

| Değişken | Etki |
|---|---|
| `NO_COLOR` | Tanımlıysa renk kapanır — [no-color.org](https://no-color.org) standardı |
| `EYES_COLOR` | Varsayılan renk teması, ör. `EYES_COLOR=amber` |
| `EYES_MODE` | Varsayılan çizim kipi: `braille` \| `blocks` \| `ascii` |
| `EYES_TYPE` | Varsayılan göz tipi, ör. `EYES_TYPE=dragon` |

Komut satırı seçenekleri ortam değişkenlerini her zaman ezer.

```bash
EYES_TYPE=cat EYES_COLOR=amber python eyes.py
```

---

## Terminal desteği

| Terminal | Kip | Renk | Fare |
|---|---|---|:--:|
| Windows Terminal | braille | truecolor | ✓ |
| cmd.exe (conhost) | yarım blok | 16 renk, konsol API | ✓ |
| PowerShell (conhost) | yarım blok | 16 renk, konsol API | ✓ |
| PowerShell 7 / WT içinde | braille | truecolor | ✓ |
| macOS Terminal.app | braille | 256 renk | ✓ |
| iTerm2 | braille | truecolor | ✓ |
| GNOME Terminal / Konsole | braille | truecolor | ✓ |
| Alacritty / kitty / WezTerm | braille | truecolor | ✓ |
| tmux / screen | braille | 256 renk | ✓ |
| SSH oturumu | braille | terminale göre | ✓ |
| Ham Linux konsolu (tty) | yarım blok | 16 renk | ✗ |
| `TERM=dumb` / boru hattı | ascii | yok | ✗ |

Fare çalışmıyorsa gözler kendiliğinden gezinmeye başlar — program yine de
tam olarak çalışır.

### Terminalinizi ölçün

```bash
python eyes.py --diag
```

```
👁  TERMINAL EYES - diagnostics

  eyes.py version    2.0
  python             3.13.13
  platform           linux
  TERM               -
  TERM_PROGRAM       -
  COLORTERM          -
  Windows Terminal   no
  tmux/screen        no
  SSH                no
  stdout tty         no
  stdin tty          no
  console API (win)  no
  ANSI/VT            OFF (direct console API)
  color              none
  unicode            yes
  braille            yes
  block glyphs       yes
  mouse              no
  terminal size      100x34
  selected mode      braille
  eye type           human - Realistic human eye
  layout             side  eye=34x16 brow=4

  notes:
    - no mouse events -> the eyes wander on their own
```

> Yukarıdaki çıktı boru hattına yönlendirilmiş bir kabuktan alınmıştır;
> bu yüzden `stdout tty` ve `ANSI/VT` kapalı görünür. Gerçek bir terminalde
> bu satırlar `yes` / `on` olur.

---

## Nasıl çalışıyor

```
  fare / klavye / pencere olayı
            │
            ▼
   ┌──────────────────────┐   uyandır   ┌──────────────┐
   │  girdi iş parçacığı  │ ──────────► │  ana döngü   │
   │  WindowsConsoleInput │             └──────┬───────┘
   │  WindowsCursorPoller │                    │
   │  VTInput             │                    ▼
   └──────────────────────┘         ┌────────────────────┐
                                    │ Eyes: animasyon    │
                                    │ bakış, kırpma, kaş │
                                    └─────────┬──────────┘
                                              ▼
                                    ┌────────────────────┐
                                    │ EyeRaster          │
                                    │ normalize geometri │
                                    │ + kare önbelleği   │
                                    └─────────┬──────────┘
                                              ▼
                                    ┌────────────────────┐
                                    │ Screen             │
                                    │ çift tampon, fark  │
                                    └─────────┬──────────┘
                                              ▼
                                    ┌────────────────────┐
                                    │ Terminal           │
                                    │ VT / konsol API    │
                                    └────────────────────┘
```

**Tasarım kararları:**

1. **Olay tabanlı döngü.** Klasik `while True: draw(); sleep(1/60)` yaklaşımı
   yerine girdi iş parçacıkları bir `Event` tetikler. Fare kımıldadığı an
   döngü uyanır; boştayken 10 FPS'e kadar yavaşlar. Böylece hem gecikme düşük
   hem işlemci kullanımı neredeyse sıfır olur.

2. **Normalize geometri.** Bütün şekil sabitleri yarı-genişlik / yarı-yükseklik
   oranıdır. Göz boyutu ve alt-ızgara çözünürlüğü ne olursa olsun
   (braille 2×4, blok 1×2, ascii 2×4) aynı şekil ortaya çıkar.

3. **İki katmanlı rasterleştirme.** İristen bağımsız katman (sklera, kapak,
   halo) bir kez üretilip önbelleğe alınır; her karede yalnızca iris, bebek,
   parlama ve kırpma yeniden hesaplanır.

4. **Kare önbelleği.** Aynı bakış / kırpma / kaş birleşimi tekrar gelirse hazır
   kare kullanılır. Önbellekli çizim **~0,006 ms** sürer.

5. **Fark boyama.** `Screen` iki hücre matrisi tutar ve yalnızca değişen
   hücreleri yazar. Çıktı hacmi tam yeniden çizime göre **~8,7 kat** düşüktür.

6. **Kademeli geri çekilme.** VT yoksa `WriteConsoleW` +
   `SetConsoleTextAttribute`. Braille yoksa blok, blok yoksa ASCII.
   Renk yoksa gri rampa. Hiçbir aşamada program çökmez.

7. **Temiz çıkış.** `atexit` ve sinyal işleyicileriyle alternatif ekran
   tamponu, imleç görünürlüğü, konsol modu, kod sayfası ve terminal
   öznitelikleri her koşulda geri yüklenir.

8. **Aynalama.** `sc_tilt` (gövde yatıklığı), `br_slope` (kaş eğimi) ve
   `gl_dx` (parlama kayması) sağ gözde otomatik aynalanır, böylece iki göz
   her zaman birbirinin simetriğidir.

---

## Performans

100×34 terminal, braille + renk, 200 karelik ölçüm
(`python eyes.py --bench --type <ad>`):

| Göz tipi | Önbelleksiz | Önbellekli |
|---|--:|--:|
| `human` | 0,49 ms | 0,006 ms |
| `owl` | 0,90 ms | 0,014 ms |
| `cat` | 0,55 ms | 0,008 ms |
| `dragon` | 0,41 ms | 0,006 ms |
| `anime` | 0,79 ms | 0,011 ms |
| `cute` | 0,78 ms | 0,011 ms |
| `pixel` | 0,80 ms | 0,010 ms |
| `robot` | 0,58 ms | 0,008 ms |
| `alien` | 0,33 ms | 0,007 ms |
| `sleepy` | 0,42 ms | 0,006 ms |
| `angry` | 0,40 ms | 0,005 ms |

**Girdi → ekran gecikmesi:** en iyi 3,3 ms · ortanca **4,8 ms** · en kötü 37 ms.

---

## Sorun giderme

<details>
<summary><b>Gözler bozuk kutucuk olarak görünüyor</b></summary>

Yazı tipiniz braille karakterlerini (`U+2800`–`U+28FF`) içermiyor. cmd.exe ve
PowerShell'in varsayılan yazı tipleri (Consolas, Lucida Console) içermez.

```bash
python eyes.py --blocks
```

Kalıcı çözüm için ya Windows Terminal kullanın ya da `EYES_MODE=blocks`
tanımlayın.
</details>

<details>
<summary><b>Renk yok</b></summary>

```bash
python eyes.py --diag
```

çıktısında `color` satırına bakın. `NO_COLOR` tanımlıysa renk bilerek
kapatılır. Zorlamak için:

```bash
python eyes.py --color green --truecolor
```
</details>

<details>
<summary><b>Fare takibi çalışmıyor</b></summary>

- **Windows** — Konsolda "QuickEdit Mode" açıkken fare olayları programa
  ulaşmaz. Program bunu otomatik kapatıp çıkışta geri açar; yine de olmuyorsa
  Özellikler → Seçenekler → QuickEdit Mode işaretini kaldırın.
- **Unix** — Terminaliniz SGR 1006 fare bildirimini desteklemiyor olabilir.
- Her iki durumda da gözler kendiliğinden gezinir; `--no-mouse` ile bunu
  kalıcı hâle getirebilirsiniz.
</details>

<details>
<summary><b>"enlarge the terminal - the eyes do not fit"</b></summary>

Pencere çok küçük. Ya büyütün ya da:

```bash
python eyes.py --size small
python eyes.py --stack        # dikey yerleşim dar pencerelerde daha iyi
```
</details>

<details>
<summary><b>Çıktıyı dosyaya yönlendirdim, boş geldi</b></summary>

Canlı kip bir TTY ister. Tek kare almak için:

```bash
python eyes.py --once --ascii > goz.txt
```
</details>

<details>
<summary><b>Ekran titriyor veya artık karakterler kalıyor</b></summary>

Bazı eski terminaller alternatif ekran tamponunu yanlış uygular:

```bash
python eyes.py --no-alt
```

Kare hızını düşürmek de yardımcı olabilir: `--fps 30`.
</details>

---

## Kendi göz tipini ekle

Göz tipleri tek çağrılık tanımlardır. `eyes.py` içinde diğer `_et(...)`
satırlarının yanına ekleyin:

```python
_et("zombie", "Zombie: sunken and dull",
    theme="gray", aspect=0.44,
    sc_rx=0.96, sc_ry=0.88, sc_pow=1.4,
    ir_rx=0.30, ir_ry=0.62, ir_edge=0.78,
    pu_rx=0.14, pu_ry=0.30,
    gl_rx=0.0, gl_ry=0.0,          # parlama yok -> olu bakis
    lid_rest=0.18,                 # kapaklar hafif dusuk
    br_slope=-0.10, br_thick=0.11)
```

Tanımlamadığınız her alan `EyeType.DEFAULTS` değerini alır. Önemli alanlar:

| Alan | Anlamı |
|---|---|
| `aspect` | `eye_h / eye_w` oranı |
| `sc_rx` `sc_ry` `sc_pow` `sc_tilt` | Sklera (göz akı): yarıçaplar, süperelips üssü, yatıklık |
| `ir_rx` `ir_ry` `ir_pow` `ir_edge` | İris: yarıçaplar, kenar halkasının başladığı yer |
| `pu_rx` `pu_ry` `pu_pow` `pu_hollow` | Bebek: yarıçaplar, diyafram boşluğu (robot) |
| `gl_dx` `gl_dy` `gl_rx` `gl_ry` `gl2` | Parlamalar. `gl_rx=0` parlamayı tamamen kapatır |
| `max_off` | Bakışın merkezden en fazla ne kadar kayabileceği |
| `lid_rest` | Dinlenme hâlinde kapak kapanıklığı (uykulu görünüm) |
| `br_slope` `br_curve` `br_thick` `br_show` | Kaş: eğim, kavis, kalınlık, görünürlük |
| `e_lid` `e_shadow` `e_halo` | Kapak, gölge ve hâle bantlarının kalınlığı |

Eklerken şekil sabitlerinin **normalize** olduğunu unutmayın: hepsi
yarı-genişliğin veya yarı-yüksekliğin oranıdır, piksel değil.

Doğrulayın:

```bash
python eyes.py --list-types
python eyes.py --type zombie --once
python eyes.py --type zombie --bench
```

---

<div align="center">

**👁 Terminal Eyes v2.0** — tek dosya · sıfır bağımlılık · her terminal

</div>
