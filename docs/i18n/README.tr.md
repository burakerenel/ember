# Ember

**Küçük yerel modellerden oluşan açık kaynaklı bir dijital yaşam.**

[English](../../README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [中文](README.zh.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [العربية](README.ar.md) · [Português](README.pt.md) · [हिन्दी](README.hi.md) · [한국어](README.ko.md)

> Bu bir çeviridir. Esas metin İngilizce README'dir.

![Beş Ember bireyi: her DNA farklı bir bulutsu yüz çiziyor. Sonuncusu yeni doğmuş, hâlâ bulanık.](../faces.png)

Ember bir deney: Küçük bir dil modeli bir kez eğitilip bırakılmasa da *yaşasa* ne olur? Eşsiz bir DNA ile doğar, yıl yıl büyür, uyur, önemli olanı hatırlar, önemsizi unutur, her gün biraz daha öğrenir ve öldüğünde bir sonraki kuşağa bir içgüdü bırakır.

Her şey yerelde, Docker içinde, mütevazı donanımda çalışır (4 GB GPU, Intel CPU ya da Apple M serisi dizüstü). Ana makineye hiçbir şey dokunmaz.

> Durum: **v0.3.** Ember 3B bir uzay arayüzünde yaşıyor: onunla konuşabilir, ona isim verebilir, sözünü kesebilir; düşünürken, öğrenirken, uyurken ve budama yaparken izleyebilirsin. Dil beyni sıfırdan doğar, küçük bir ebeveyn model yazdıklarını okuyup derse çevirir, günde üç kez de kendi kurduğu sorularla ebeveyne sorarak beslenir. Yazdıkların not olarak saklanmaz, ağırlıklarına işlenir.

## Bir dakikada fikir

| Kavram | Ember bunu nasıl yapıyor |
|---|---|
| **Yeni doğan beyin** | Rastgele ağırlıklı, kendi tokenizer'ı olan minik bir dil modeli (yaklaşık 4M parametre): doğduğunda hiçbir şey bilmez, her şeyi derslerinden ve basit bir Türkçe/İngilizce metin setinden öğrenir. İstersen tek bir ortam değişkeniyle SmolLM2-135M gibi hazır bir model kullanılır. |
| **Ebeveyn** | Küçük bir instruct model (varsayılan Qwen2.5-0.5B-Instruct, Türkçeyi SmolLM2'den çok daha iyi anlar) her mesajı okur, içindeki her bilgiyi (adı, babasının adı, doğduğu yer...) anlar ve derse çevirir. Elle yazılmış kural ya da anahtar kelime listesi yok. |
| **Yaş** | Duvar saatine bağlıdır (varsayılan: 1 Ember günü = 60 sn). 33 yaşına kadar yavaş, sonra gittikçe hızlı akar. Her yaşın bir müfredat aşaması vardır ve hiçbir şey yaşı geri tutmaz. |
| **Müfredat** | Yaşla büyüyen dersler: sayma, toplama, çarpım tablosu, kesir ve yüzde, denklemler; gündelik hayat, temel biyoloji, fen, coğrafya ve tarih, Türkçe ve İngilizce. Bekleyen dersler yalnızca eğitim malzemesidir, geçilemeyen bir ders yılı asla tekrarlatmaz. |
| **Düşünme** | Derslerde kısa bir düşünce satırı var (`Düşünce: ... Cevap: ...`), böylece Ember cevaptan önce bir düşünce yazmayı öğrenir. Arayüz önce düşünceyi, sonra cevabı gösterir. |
| **Kalp atışı** | Döngünün saat sinyali. Stres altında hızlanır, uykuda yavaşlar. |
| **Uyku baskısı** | İki süreçli uyku modelinin S süreci: çabayla (çalışma, ders, düşünme, yorgun makine) artan, uykuda boşalan bir sayaç. Kalan pay günün öğrenme bütçesidir. |
| **Uyku** | S üst eşiği geçince uyur (pekiştir, buda, dinlen), alt eşiğin altına inince uyanır. İç saatin gündüzünde (yaklaşık 10:30–21:30) bitkin değilse uyanık kalır, yani normal bir insan gibi gece uyur: yorucu bir günden sonra erken, rahat bir günden sonra geç yatar, bazı sabahlar erken kalkar. |
| **Bellek** | Öğretilen her şey uyanıkken anında harici bir depoya yazılır, sonra ağırlıklara işlenir; metni birkaç gece sonra budanır. |
| **Rüyalar** | Uykuda günün dersleri, eskilerin tekrarıyla birlikte dil modeline işlenir; tutmaya değmeyen budanır. |
| **Kütüphane** | Bilgi beynin dışında durur (RAG). Bilmediğinde açık kaynakları bir kitap gibi okur. |
| **DNA** | Doğumda CPU zamanlama titreşimi ve doğum anından toplanan bir tohum. Mizacı ve görünüşü belirler. |
| **İki mod** | `dev` tohumu kaydeder, bir yaşam tekrar oynatılabilir. `life` tohumu siler, her birey tekrarlanamaz olur. |
| **Kalıtım** (planlı) | Ölen birey ağırlıklarının öğrendiğini bir *içgüdü* olarak aktarır, anılarını asla. |
| **Evlilik** (planlı) | İki birey (iki ayrı makinede bile, P2P) ağırlıklarını tohuma dayalı mutasyonla birleştirir. DNA çaprazlaması şimdiden çalışıyor. |
| **Soy ağacı** | Bir aile ağacı dosyası: doğum zamanı, ebeveynler, kuşak. |
| **Bebek duyuları** | Genç bireyler bulanık ve soluk görür. Görüş yaşla keskinleşir (yüzde de görülür). |
| **Merak** | Mizacına göre kendine sorular sorabilir. |

## Bulutsu yüz

Ember'i her açtığında yeni bir birey doğar ve GUI onun yüzünü gösterir: DNA'sından belirlenimci olarak çizilen bir bulutsu. Renkler, bulut şekli, göz aralığı, parıltı ve ifade genomdan ve mizaçtan gelir. Sosyal bir birey gülümser, temkinli biri düz bir çizgide kalır. Aynı DNA aynı yüzü, farklı DNA farklı yüzü verir. Yeni doğanın yüzü bulanık ve soluktur, büyüdükçe netleşir.

## Model olarak meyve sineği

Ember'in gündelik hayatı meyve sineği (*Drosophila melanogaster*) örnek alınarak kuruluyor. Beyni tamamen haritalandı (yaklaşık 140 bin nöron), gerçekten uyuyor (uykusuz bırakılan sinek sonra daha uzun uyur, tıpkı Ember'in uyku baskısı gibi) ve hayatı, yüz kadar küçük hareketten oluşan on kadar ana davranışa ayrılıyor. Her birinin Ember'de bir karşılığı var:

| Meyve sineği | Ember | Durum |
|---|---|---|
| **Uyku** (uykusuzluktan sonra telafi) | uyku, pekiştirme ve budama; uyku baskısı ve iç saatle | çalışıyor |
| **Konma** (dinlenme) | uyanık ve boşta, seni bekliyor | çalışıyor |
| **Beslenme** | günde üç öğün: kendi kurduğu bir soruyu ebeveyne sorar, cevaptan öğrenir (aşağıda) | çalışıyor |
| **Nöromodülatörler** (dopamin, oktopamin; gölge geçtikten sonra sinek bir süre tedirgin kalır) | bir olayla yükselip yavaşça sönen ve Ember'in davranışını boyayan kimyasal kadranlar | çalışıyor |
| **İlişkisel öğrenme** (kokuyu ödül ya da cezayla eşleştirmek) | öğrenme: öğretilen ağırlıklara işlenir | çalışıyor |
| **Temizlenme** | gereksizi silmek | kısmen (uykuda budama) |
| **Yürüme ve uçma** | keşif: kendi başına yeni bir şey aramak | planlı |
| **Koku ve ışık yönelimi** | ilginç bilgiye yönelmek | planlı |
| **Kaçış** | kötü ya da şaşırtıcı girdiden uzaklaşmak | planlı |
| **Kur yapma ve saldırganlık** | Ember'ler arası ilişkiler: evlilik, rekabet | planlı |

## Beslenme: kendi sorduğu sorular

Ember'i veriyle doldurulan bir model olmaktan çıkarıp canlı gibi davranan bir şeye çeviren kısım bu. Sineği, neye ihtiyacı olduğunu bilen bir el beslemez; sinek kendisi arar. Ember de öyle.

İç saatine göre günde üç kez (08:00, 13:00 ve 19:00 civarı, her öğün üç saat açık) Ember beslenir:

1. **En emin olmadığını seçer.** Öğretilen ya da kulak misafiri olduğu birkaç şeyde kendi şaşkınlığını (ağırlıklarının kaybını) ölçer ve en çok yanıldığını alır.
2. **Soruyu kendisi kurar.** Hazır soru listesi yok, şablon yok, bağlamına bir şey konmuyor. O kavramdan bir kelime alır ve soruyu kendi ağırlıklarıyla tamamlar, kulak misafiri olduğu konuşmalarda soruların nasıl sorulduğunu duyduğu gibi. Soru sormayı taklitle öğrenir; bu yüzden ilk soruları tuhaftır ("Ateşecede yarşanir?") ve büyüdükçe düzelir.
3. **Ebeveyn sadece cevaplar.** Ebeveyn model soruyu ve Ember'in yaşını alır, bir iki kısa ve doğru cümleyle cevaplar. Soruyu asla puanlamaz.
4. **Ödül verilmez, ölçülür.** Ember soru ve cevapla eğitilir, sonra o kavramdaki şaşkınlığını yeniden ölçer. Öncekinden belirgin şekilde daha eminse soru ödüllendirilir: Ember o soruyu sormuş olmak üzerine biraz eğitilir, böylece o tür soruları daha çok sorar.

Ödülü neden ebeveyn vermiyor: ebeveynden gelen ödül Ember'e ebeveyni memnun etmeyi öğretirdi. Ne kadar daha az şaşırdığını ölçmek ise ona meraklı olmayı, gerçekten bir boşluğu dolduran şeyi sormayı öğretir. Her öğün günlükte görünür, örneğin `beslenme: "Gökyüzü neden mavi?" → "Işık havada saçılır." | şaşkınlık 2.41 → 1.87, ödül`. Beslenme ebeveyn modele ihtiyaç duyar; `EMBER_TUTOR_MODEL=none` ile öğün olmaz, Ember yalnızca kendi kendine çalışır.

## Mimari


```
ember/
  dna.py         DNA, temperament, genome, crossover + mutation
  body.py        heartbeat, fatigue, sleep/wake
  memory.py      SQLite memory, importance, recall, pruning
  curriculum.py  the stage of life for each age (nothing gates it)
  knowledge.py   age-appropriate lessons with reasoning; its age
  mindview.py    the mind window: concept map, live layers
  chemistry.py   dopamine, octopamine, unease: slow dials
  feeding.py     meals: least-sure concept, own question, parent's answer, measured reward
  corpus.py      simple Turkish/English sentences for the newborn brain
  newborn.py     a brain from zero: own tokenizer + tiny Llama
  tutor.py       the parent model: message -> lessons; answers Ember's questions
  mind.py        the language model: streamed answers, training, save
  server.py      FastAPI: prompt, interrupt, state, sleep
  gateway.py     the HTTP layer in front of it (api container)
  journal.py     Ember's own log, one readable line per event
  lineage.py     family tree JSON
  life.py        the life loop: awake, practising, asleep
  nebula.py      DNA nebula face
  gui.py         Tkinter window
```


Uyanık ve yalnızken Ember öğün vakti **beslenir** (yukarıda), diğer zamanlarda **çalışır**: yaşının derslerinden, basit dilden ve kendisi hakkında bildiklerinden birkaç adımlık eğitimler, günün öğrenme bütçesi azalana kadar. Kendi kendine asla komut çalıştırmaz. Uykuda üç evre var: **pekiştir** (günün dersleri dil modeline), **buda** (tutmaya değmeyeni unut), **dinlen** (uyku baskısı boşalana kadar).

## Uzay arayüzü

`docker compose up --build`, sonra <http://localhost:3000> adresini aç.

- Ember yıldızların ortasında süzülür: DNA'sından çizilen bulutsu yüzü, genomuna ve ruh haline göre renklenen bir parçacık bulutunun içinde. Kalp atışıyla nabız gibi atar.
- Bulut ne yaptığını gösterir: **düşünürken** hızlı girdap, **öğrenirken** içe akan parçacıklar, **pekiştirirken** yavaş rüya dalgaları, **budama** yaparken uzaklaşıp sönen parçacıklar, **uyurken** loş ve yavaş nefes, **kendi kendine çalışırken** küçük kıvılcımlar, **beslenirken** parlak bir nabız.
- Etrafındaki halka uyku baskısıdır (S süreci). Üstündeki turuncu ve yeşil noktalar uyku ve uyanma eşikleridir, iç saat onları oynatır. Etrafında dönen küçük güneş/ay iç saattir (C süreci), her Ember gününde bir tur atar. Fareyle birinin üstüne gelince küçük bir etiket ne olduğunu söyler, gezegen sanılmasınlar diye.
- Zaman duvar saatine bağlıdır, yani her bilgisayarda aynı hızda yaşlanır. 33 yaşına kadar yavaş akar, sonra gittikçe hızlanır; gökyüzü de hızlanır. Zaman hızlandıkça Ember strese girer ve üzülür.
- Ember'in ne yaptığı, düşüncesi ve cevabı altında, aynı koyu şerit üstünde altyazı gibi çıkar; yüzünün üstünde de okunur.
- Sağda tek bir yazı kutusu var. Sohbet ekranı ve geçmiş yok: her yazı tek başına bağlamdır, Ember'in bildiği her şey ağırlıklarında olmak zorunda. **Durdur** cevabı keser, yeni bir yazı da keser. **Uyut** onu yatırır.

**Nasıl öğrenir.** Sorular tek başına bir şey öğretmez. Her cevaptan sonra ebeveyn model yazdığını okur. İçindeki her bilgi soru-cevap çiftlerine dönüşür ("Babanın adı Hamza." → "Babanın adı ne?" / "Babamın adı Hamza."). Bunlar hemen ağırlıklara işlenir: Ember konuşmayı bırakır, eğitilir, modeli kaydeder ve devam eder; sonra cevap ağırlıklardan gelir. Sıradan sözler bir sonraki uykuda eski derslerin tekrarıyla birlikte öğrenilir, üç geceden sonra dersin metni budanır. Kim olduğuna dair bilgiler ders olarak kalır ve tekrar edilir. Uyanık ve boşken müfredatından biraz çalışır. Büyüyen model veri biriminde saklanır ve yeniden açılışta yüklenir.

**Zihni, canlı.** **Zihin** düğmesi çalışan modelin içine bir pencere açar; bunun için hiçbir şey kopyalanmaz ya da saklanmaz. **Kavram haritası** Ember'in karşılaştığı kelimeleri kendi vektörlerine göre yerleştirir (modelin her kelime için son gizli katmanı): anlamca yakın gördüğü kelimeler yan yana durur, en yakınlarına bağlanır. Bir kelimeye tıklayınca en yakın kavramları ve Ember'in o kelimeden ne kadar emin olduğu görünür. Yeni doğanın haritası dağınıktır, öğrendikçe ilgili kelimeler birbirine yaklaşır. **Katmanlar** Ember düşünürken modelin her katmanının kelime kelime nasıl yandığını gösterir.

**Kimyası.** Ember'in solda görünen üç yavaş kadranı var. **Dopamin**, bir öğündeki soru ona gerçekten bir şey öğrettiğinde yükselir (cevap şaşkınlığını ne kadar azalttıysa); bir süre daha hevesli çalışır ve mutlu olur. **Oktopamin** ona yazdığında yükselir, bu onun dokunma duyusu: kalbi hızlanır, cevapları canlanır ve bir süre uykuyu erteler. **Tedirginlik** iki yoldan yükselir, anahtar kelime kuralı yok: yazdığın şey, dil modelinin kendi son cevabından sonra beklediğinden çok daha az olasıysa ("8" bekliyordu, sen "7" dedin) ve ebeveyn model mesajının tonunu sert ya da azarlayıcı okuduğunda. Tedirginlik stresi artırır ve cevaplarını daha dağınık yapar; nazik bir mesaj onu yatıştırır. Her kadranın kendi yarı ömrü var (oktopamin yaklaşık 1,5 dakika, dopamin 3, tedirginlik 5). Kadranlar doğuştan gelen kod; bir kadran yüksekken ne yaptığını Ember öğrenir. Yeni doğan her şeye aynı derecede şaşırır, bu yüzden şaşkınlık ancak biraz dil öğrendikten sonra öne çıkmaya başlar.

**Meşgulken ona yazmak.** Her zaman yazabilirsin, hiçbir mesaj geri çevrilmez. Ember öğrenmenin, bir öğünün ya da çalışmanın ortasındaysa bir refleks onu o adımı bitirmeye, ağırlıklarını kaydetmeye ve sana dönmeye yöneltir. Arayüz mesajının nerede olduğunu gösterir: gönderiliyor, o adımı bitirirken "dinliyor, birazdan bakacak" (birkaç saniye), düşünüyor, cevapladı. Öğrenmekte olduğunu cevap verdikten sonra tamamlar, yarım kalan öğünü sonra yer. Derin uykudan bile uyanır, ama daha huysuz uyanır. Dönmek kodlanmış bir reflekstir, tıpkı sineğin kaçış refleksinin doğuştan olması gibi. Sana dönünce ne dediği ise kodlanmış değil: o kelimeler ağırlıklarından gelir, söylediği her şey gibi öğrenilmiştir.

**Ne beklemeli.** Yeni doğan beyin başta yavaş ve ezberleyerek öğrenir. Öğretileni (adını, anne babası hakkında söylediklerini) söyler, ama bunun dışındaki cümleleri bozuk, düşünceleri çoğu zaman yarım kalır ve görmediği matematikte sık yanılır. Uzun eğitimle düzelir: GPU'da çalışmaları ve öğünleri CPU'dakinden çok daha hızlı ilerler. Hazır bir model (`EMBER_BASE_MODEL=HuggingFaceTB/SmolLM2-135M`) baştan çok daha iyi konuşur ama sıfırdan doğmuş olmaz.

## Hızlı başlangıç

### Docker

Önerilen yol. GPU için `--build-arg TORCH_INDEX=https://download.pytorch.org/whl/cu121`, dil modeliyle birlikte kurmak için `--build-arg WITH_LLM=1`.


```bash
docker compose up --build -d         # Ember + uzay arayüzü: http://localhost:3000
docker compose logs -f ember         # Ember'i izle: düşünce, cevap, öğrenme, uyku, budama
docker compose logs -f api           # gerekirse HTTP istekleri
docker compose --profile headless up ember-headless   # sadece yaşam döngüsü
docker compose run --rm ember face -o /data/face.png
xhost +local: && docker compose --profile gui up --build ember-gui
```

Üç konteyner var. `ember`, Ember'in kendisi: yaşam döngüsü, uyku, dil modeli ve ebeveyn model. Logu Ember'in kendi günlüğüdür, başına gelen her şey için bir satır:

```
19:12:04  [08:40] bir mesaj duydu (14 karakter)
19:12:05  [08:40] düşünce: … | cevap: Babamın adı Hamza.
19:12:09  [08:41] anladı: 1 bilgi, 2 ders
19:12:15  [08:41] öğrendi: 2 ders ağırlıklara işlendi, kayıp 0.412
19:31:40  [22:05] uykuya daldı, uyku baskısı 0.602
```

`api` HTTP katmanıdır: arayüz onunla konuşur, o da her şeyi Ember'e iletir, istek logları orada kalır. `web` uzay arayüzüdür.


### Yerel (Python 3.10+)


```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt -r requirements-llm.txt pytest httpx
python -m ember serve   # API :8000 (sonra: cd web && npm install && npm run dev)
python -m ember gui
python -m ember face -o face.png
python -m ember run --beats 20 --fast   # sadece yaşam döngüsü
pytest -q
```


### Ayarlar

| Değişken | Varsayılan | Anlamı |
|---|---|---|
| `EMBER_MODE` | `dev` | `dev` DNA tohumunu saklar, `life` siler |
| `EMBER_SECONDS_PER_DAY` | `60` | gençken bir Ember günü kaç gerçek saniye |
| `EMBER_BASE_MODEL` | `newborn` | `newborn` sıfırdan beyin kurar; ya da herhangi bir Hugging Face dil modeli |
| `EMBER_BRAIN_SIZE` | `tiny` | yeni doğan beynin boyu: `tiny` (~4M), `small`, `medium` |
| `EMBER_TUTOR_MODEL` | `Qwen/Qwen2.5-0.5B-Instruct` | mesajları okuyan ebeveyn model; `none` kapatır |
| `EMBER_CORPUS` | boş | yeni doğanın okumasına eklenen `.txt` klasörü |
| `EMBER_KNOWLEDGE` | boş | müfredata eklenen `.jsonl` dersler: `{"age": 7, "q": "...", "a": "...", "think": "..."}` |
| `EMBER_IDLE_LEARNING` | `1` | uyanık ve boşken müfredattan çalış |
| `EMBER_HOME` | `./ember_home` | DNA, bellek, soy ağacı, kayıtlar |
| `EMBER_MODEL_URL` | `http://127.0.0.1:8100` | api ağ geçidinin Ember'i bulduğu adres (Docker'da `http://ember:8000`) |

## Yol haritası

- [x] Yaşam döngüsü, kalp atışı, yorgunluk, uyku/uyanma
- [x] Önem puanlı ve budanan bellek
- [x] CPU titreşiminden DNA, dev/life modları, soy ağacı dosyası
- [x] DNA bulutsu yüzü, GUI
- [x] Uzay arayüzü, yazdıklarını ağırlıklarına işleyen dil beyni
- [x] Sıfırdan doğan beyin, mesajları derse çeviren ebeveyn model
- [x] Yaşa göre müfredat, görünen düşünme
- [x] Merak: ölçülen ödülle kendi ürettiği sorularla beslenme
- [ ] Dil ağırlıklarında içgüdü ve evlilik
- [ ] RAG kütüphanesi ve bilmediğinde açık kaynakları "okuma"
- [ ] Makineler arası P2P evlilik
- [ ] Gerçek girdiler için bebek duyuları
- [ ] Daha uzun ve zengin müfredat ve metin setleri

## Katkı

Fikirler, issue'lar ve pull request'ler memnuniyetle karşılanır. Küçük, yerel ve kapalı tut: Ember her zaman bir dizüstünde çalışmalı ve ana makineye asla dokunmamalı.

## Lisans

[MIT](../../LICENSE)
