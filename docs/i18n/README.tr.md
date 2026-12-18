# Ember

**Küçük yerel modellerden oluşan açık kaynaklı bir dijital yaşam.**

[English](../../README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [中文](README.zh.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [العربية](README.ar.md) · [Português](README.pt.md) · [हिन्दी](README.hi.md) · [한국어](README.ko.md)

> Bu bir çeviridir. Esas metin İngilizce README'dir.

![Beş Ember bireyi: her DNA farklı bir bulutsu yüz çiziyor. Sonuncusu yeni doğmuş, hâlâ bulanık.](../faces.png)

Ember bir deney: Küçük bir dil modeli bir kez eğitilip bırakılmasa da *yaşasa* ne olur? Eşsiz bir DNA ile doğar, yıl yıl büyür, uyur, önemli olanı hatırlar, önemsizi unutur, bir sonraki aşamaya geçmek için sınavlardan geçer ve öldüğünde bir sonraki kuşağa bir içgüdü bırakır.

Her şey yerelde, Docker içinde, mütevazı donanımda çalışır (4 GB GPU, Intel CPU ya da Apple M serisi dizüstü). Ana makineye hiçbir şey dokunmaz.

> Durum: **v0.2.** Ember artık 3B bir uzay arayüzünde yaşıyor: onunla konuşabilir, ona isim verebilir, sözünü kesebilir; düşünürken, öğrenirken, uyurken ve budama yaparken izleyebilirsin. Yazdıkların not olarak saklanmaz, ağırlıklarına işlenir.

## Bir dakikada fikir

| Kavram | Ember bunu nasıl yapıyor |
|---|---|
| **Sabit beyin** | Hiç büyümeyen küçük bir temel model. Varsayılan: SmolLM2-135M, yani Ember "aptal doğar" ve öğrenmek zorundadır. Tek bir ortam değişkeniyle başka bir model (örneğin ~2B) takılabilir. |
| **Yaş** | Zaman ayarlanabilir bir ölçekte akar (varsayılan: 1 yıl = 60 sn). Her yaşın bir müfredat aşaması vardır. |
| **Sınavlar** | Her doğum gününde aşama sınavı yapılır. Geçerse sonraki aşama açılır, geçemezse yılı tekrarlar. |
| **Kalp atışı** | Döngünün saat sinyali. Stres altında hızlanır, uykuda yavaşlar. |
| **Yorgunluk** | Gerçek çalışma sinyallerinden çıkarılır: CPU yükü, bellek baskısı, sıcaklık. İş ve hatalar yorar. |
| **Uyku** | Homeostaz: yeterince yorulunca uyur, yeterince dinlenince uyanır. |
| **Bellek** | Uyanıkken anında harici bir depoya yazılır. Önem = sürpriz (tahmin hatası) + sonuç (çıkış kodları) + tekrar + hedefle ilgisi. |
| **Rüyalar** | Uykuda önemli anılar küçük bir LoRA adaptörüne işlenir, az kullanılan önemsiz anılar budanır. |
| **Kütüphane** | Bilgi beynin dışında durur (RAG). Bilmediğinde açık kaynakları bir kitap gibi okur. |
| **İlk beceri** | Bir terminal ajanı: sandbox içinde komut çalıştırır, çıkış kodlarından ve doğrulama komutlarından otomatik geri bildirim alır (Apache kur, sonra `curl` ile dene). |
| **DNA** | Doğumda CPU zamanlama titreşimi ve doğum anından toplanan bir tohum. Mizacı ve görünüşü belirler. |
| **İki mod** | `dev` tohumu kaydeder, bir yaşam tekrar oynatılabilir. `life` tohumu siler, her birey tekrarlanamaz olur. |
| **Kalıtım** | Ölen birey LoRA'sını bir *içgüdü* olarak aktarır, anılarını asla. |
| **Evlilik** | İki birey (iki ayrı makinede bile, P2P) LoRA ağırlıklarını tohuma dayalı mutasyonla birleştirebilir. |
| **Soy ağacı** | Bir aile ağacı dosyası: doğum zamanı, ebeveynler, kuşak, sınav sonuçları. Seçilim sınavlarla olur. |
| **Bebek duyuları** | Genç bireyler bulanık ve soluk görür. Görüş yaşla keskinleşir (yüzde de görülür). |
| **Merak** | Mizacına göre kendine sorular sorabilir. |

## Bulutsu yüz

Ember'i her açtığında yeni bir birey doğar ve GUI onun yüzünü gösterir: DNA'sından belirlenimci olarak çizilen bir bulutsu. Renkler, bulut şekli, göz aralığı, parıltı ve ifade genomdan ve mizaçtan gelir. Sosyal bir birey gülümser, temkinli biri düz bir çizgide kalır. Aynı DNA aynı yüzü, farklı DNA farklı yüzü verir. Yeni doğanın yüzü bulanık ve soluktur, büyüdükçe netleşir.

## Mimari


```
ember/
  dna.py         DNA, temperament, genome, crossover + mutation
  body.py        heartbeat, fatigue, sleep/wake
  memory.py      SQLite memory, importance, recall, pruning
  sandbox.py     commands + exit-code / verification feedback
  curriculum.py  stages per age + exams
  brain.py       PyTorch + LoRA, consolidation, instinct, marriage, SmolLM2-135M loader
  lineage.py     family tree JSON
  life.py        the life loop
  nebula.py      DNA nebula face
  gui.py         Tkinter window
```


Uyanıkken bir kalp atışı: mevcut aşamadan bir görev seç, sonucunu **tahmin et**, sandbox'ta **çalıştır**, **sürprizi** ölç, anıyı **yaz**, biraz **öğren**. Uykudayken bir kalp atışı: önemli anıları LoRA adaptörüne **işle**, gerisini **buda**.

## Uzay arayüzü

`docker compose up --build`, sonra <http://localhost:3000> adresini aç.

- Ember yıldızların ortasında süzülür: DNA'sından çizilen bulutsu yüzü, genomuna ve ruh haline göre renklenen bir parçacık bulutunun içinde. Kalp atışıyla nabız gibi atar.
- Bulut ne yaptığını gösterir: **düşünürken** hızlı girdap, **öğrenirken** içe akan parçacıklar, **pekiştirirken** yavaş rüya dalgaları, **budama** yaparken uzaklaşıp sönen parçacıklar, **uyurken** loş ve yavaş nefes, **kendi kendine çalışırken** küçük kıvılcımlar.
- Etrafındaki halka uyku baskısıdır (S süreci). Üstündeki turuncu ve yeşil noktalar uyku ve uyanma eşikleridir, iç saat onları oynatır. Etrafında dönen küçük güneş/ay iç saattir (C süreci), her Ember gününde bir tur atar.
- Zaman duvar saatine bağlıdır, yani her bilgisayarda aynı hızda yaşlanır. 33 yaşına kadar yavaş akar, sonra gittikçe hızlanır; gökyüzü de hızlanır. Zaman hızlandıkça Ember strese girer ve üzülür.
- Sağda tek bir yazı kutusu var. Sohbet ekranı ve geçmiş yok: her yazı tek başına bağlamdır, Ember'in bildiği her şey ağırlıklarında olmak zorunda. **Durdur** cevabı keser, yeni bir yazı da keser. **Uyut** onu yatırır.

**Nasıl öğrenir.** Sorular bir şey öğretmez. Bir cümle birkaç eğitim çiftine dönüşür. Ona isim verirsen ("Senin adın artık Nova.") durur, ismi bir LoRA ile öğrenir, ana ağırlıklara birleştirir, modeli kaydeder ve devam eder. Sonra "Adın ne?" diye sorduğunda cevap ağırlıklardan gelir. Geri kalan her şey bir sonraki uykuda, eski derslerin tekrarıyla birlikte öğrenilir. Üç geceden sonra dersin metni budanır, geriye yalnızca ağırlıklardaki değişiklik kalır. Büyüyen model veri biriminde saklanır ve yeniden açılışta yüklenir.

## Hızlı başlangıç

### Docker

Önerilen yol: komutlar konteynerin içinde kalır. GPU için `--build-arg TORCH_INDEX=https://download.pytorch.org/whl/cu121`, dil modeliyle birlikte kurmak için `--build-arg WITH_LLM=1`.


```bash
docker compose up --build            # Ember + uzay arayüzü: http://localhost:3000
docker compose --profile headless up ember-headless   # sadece yaşam döngüsü
docker compose run --rm ember face -o /data/face.png
xhost +local: && docker compose --profile gui up --build ember-gui
```


### Yerel (Python 3.10+)


```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt pytest
python -m ember gui
python -m ember face -o face.png
python -m ember run --beats 20 --fast
pytest -q
```


Docker dışında sandbox, `EMBER_ALLOW_EXEC=1` ayarlanmadıkça **deneme (dry-run)** modunda kalır. Bunu yalnızca atılabilir bir VM ya da konteynerde yap.

### Ayarlar

| Değişken | Varsayılan | Anlamı |
|---|---|---|
| `EMBER_MODE` | `dev` | `dev` DNA tohumunu saklar, `life` siler |
| `EMBER_SECONDS_PER_YEAR` | `60` | yaşamın bir yılı kaç gerçek saniye |
| `EMBER_BASE_MODEL` | `HuggingFaceTB/SmolLM2-135M` | herhangi bir Hugging Face dil modeli |
| `EMBER_HOME` | `./ember_home` | DNA, bellek, soy ağacı, kayıtlar |
| `EMBER_ALLOW_EXEC` | `0 / 1 (Docker)` | sandbox komutlarını gerçekten çalıştır |

## Yol haritası

- [x] Yaşam döngüsü, kalp atışı, yorgunluk, uyku/uyanma
- [x] Önem puanlı ve budanan bellek
- [x] Çıkış kodu ve doğrulama geri bildirimli sandbox
- [x] CPU titreşiminden DNA, dev/life modları, soy ağacı dosyası
- [x] LoRA ile pekiştirme, içgüdü ve evlilik
- [x] DNA bulutsu yüzü, GUI
- [ ] SmolLM2-135M'i döngüye koy: komut önersin, PEFT LoRA uykudan öğrensin
- [ ] RAG kütüphanesi ve bilmediğinde açık kaynakları "okuma"
- [ ] Makineler arası P2P evlilik
- [ ] Merak: kendi ürettiği sorular
- [ ] Gerçek girdiler için bebek duyuları
- [ ] Daha çok müfredat aşaması ve daha zor sınavlar

## Katkı

Fikirler, issue'lar ve pull request'ler memnuniyetle karşılanır. Küçük, yerel ve kapalı tut: Ember her zaman bir dizüstünde çalışmalı ve ana makineye asla dokunmamalı.

## Lisans

[MIT](../../LICENSE)
