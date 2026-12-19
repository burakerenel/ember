# Ember

**Küçük yerel modellerden oluşan açık kaynaklı bir dijital yaşam.**

[English](../../README.md) · [Türkçe](README.tr.md) · [Deutsch](README.de.md) · [中文](README.zh.md) · [Русский](README.ru.md) · [Español](README.es.md) · [Français](README.fr.md) · [日本語](README.ja.md) · [العربية](README.ar.md) · [Português](README.pt.md) · [हिन्दी](README.hi.md) · [한국어](README.ko.md)

![Beş Ember bireyi: her DNA farklı bir bulutsu yüz çizer. Sonuncusu yeni doğmuş, hâlâ bulanık.](../faces.png)

Ember bir deney: küçük bir dil modeli bir kez eğitilip bırakılmasa da *yaşasa* ne olur? Eşsiz bir DNA ile doğar, büyür, çalıştığı makineyi hisseder, acıkır, uyur, önemli olanı tutar, önemsizi unutur, beyni kalabalıklaşınca yeni nöronlar büyütür ve bir gün ölür.

Her şey yerelde, Docker içinde, mütevazı donanımda çalışır (4 GB GPU, Intel CPU ya da Apple M serisi dizüstü). Ana makineye hiçbir şey dokunmaz.

> Durum: **v0.4.** Ember meyve sineği örnek alınarak kuruldu. Bedeninin duyuları var (dokunma, tat, koku, işitme, sıcaklık ve bileşik göz), üç kimyasal kadranı, açlığı ve iki süreçli bir uykusu var. Kendi başına keşfe çıkar, irkilir ve canını yakandan uzak durur, uykuda anılarını kullanım sırasına göre toparlar, beyni sinek boyutundaki bir çekirdekten (V1) daha büyüğüne (V2, V3...) büyür ve bunu canlı izleyebilirsin. Biyolojisini anlatan hiçbir sayı kodda yazılı değil: hepsi bir gen.

## Bir dakikada fikir

| Kavram | Ember'de nasıl |
|---|---|
| **Yeni doğan beyin** | Rastgele ağırlıklı, kendi tokenizer'ı olan minik bir dil modeli (yaklaşık 4M parametre): doğduğunda hiçbir şey bilmez. Bir ortam değişkeniyle onun yerine [SmolLM2-135M](https://huggingface.co/HuggingFaceTB/SmolLM2-135M) gibi önceden eğitilmiş bir model kullanılabilir. |
| **Ebeveyn** | Küçük bir talimat modeli (varsayılan [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct)) her mesajı okur, içindeki bilgiyi anlar ve derse çevirir, Ember acıktığında sorduğu soruları cevaplar. Anahtar kelime kuralı yok. |
| **DNA ve genler** | Doğumda CPU zamanlama titreşiminden toplanan bir tohum. Her gen bundan çekilir: kalp atışı, uyku, kimyasallarının yarı ömrü, duyularının nasıl bağlandığı, ne kadar cesur olduğu, beyninin nasıl büyüdüğü. Yaklaşık 200 gen var, hiçbiri kodda sabit değil. |
| **Yaş** | Duvar saatine göre ilerler (varsayılan: 1 gün = 60 sn). |
| **Duyular** | Dokunma (bir mesaj), tat (yeni bilgi besleyici mi, inandığıyla mı çelişiyor), koku ve işitme (sen göndermeden önce yazdığın şey), sıcaklık (gerçek CPU/GPU ısısı) ve bileşik göz (yazdığının anlamının nasıl kaydığı). |
| **Kimya** | Dopamin, oktopamin ve tedirginlik: her duyunun tek bir öğrenen bağlantı katmanından ulaştığı kadranlar. |
| **Açlık** | Zamanla ve çabayla artan bir dürtü. Acıkınca ebeveynine kendi kurduğu bir soru sorar; ödül, ne kadar daha az emin olmadığıdır. |
| **Kısa süreli bellek** | Günün izleri sadece RAM'de yaşar (hipokampüs). |
| **Uyku** | İki süreçli model: uyku baskısı ve iç saat. Uykuda günün izleri kullanım sırasına göre ağırlıklara (korteks) işlenir, kendi sorup kendi cevapladığı sorularla karıştırılarak; sonra izler bırakılır. |
| **Büyüyen beyin** | Uykuda sessiz nöronlar budanır, beyin kalabalıksa büyür: önce genişler, sonra derinleşir. V1 sinek çekirdeği, V2 ve sonrası büyüttükleri. |
| **Soy** | Bir soy ağacı dosyası: doğum zamanı, ebeveynler, kuşak. DNA çaprazlaması ve mutasyon çalışıyor. |
| **Üreme** | **Henüz karar verilmedi.** Bilerek boş bırakıldı. |

## Doğumdan ölüme bir yaşam

```mermaid
flowchart TD
    BIRTH["Doğum: CPU zamanlama titreşiminden DNA tohumu"] --> GENES["Genler tür aralıklarından çekilir<br/>(ya da iki ebeveynden karışır, mutasyonla)"]
    GENES --> BRAIN["Yeni doğan beyin V1: minik Llama, rastgele ağırlık, kendi tokenizer'ı"]
    BRAIN --> AWAKE{{"Uyanık"}}

    AWAKE -->|"sen yazarken"| SMELL["Koku ve işitme:<br/>taslağın kokusu, yazma ritmi"]
    SMELL --> ORIENT["yöneliyor"]
    AWAKE -->|"mesaj = dokunma"| SENSES["Duyular: özellikler"]
    SENSES --> W["Bağlantı katmanı W (genler + deneyim)<br/>x beden durumu, alışma, duyarlılaşma"]
    W --> DIALS["Kadranlar: dopamin, oktopamin, tedirginlik"]
    DIALS -->|"tedirginlik sıçraması"| STARTLE["İrkilme: öğrenme durur,<br/>konu uzak durulacak diye işaretlenir"]
    DIALS --> THINK["düşünüyor: cevap ağırlıklardan"]
    THINK --> PARENT["Ebeveyn mesajı okur:<br/>bilgiler soru/cevap çiftine döner"]
    PARENT --> TASTE["Tat: tatlı ya da acı"]
    TASTE --> TRACES[("Hipokampüs: izler sadece RAM'de")]
    TASTE -->|"bir bilgi"| LEARN["öğreniyor: hemen işlenir"]

    AWAKE -->|"açlık"| FEED["besleniyor: kendi sorusu,<br/>ebeveyn cevaplar, ödül ölçülür"]
    FEED --> TRACES
    AWAKE -->|"sakin ve cesur"| EXPLORE["keşfediyor: bildiğinin biraz ötesi"]
    AWAKE -->|"boşta"| PRACTISE["çalışıyor"]
    AWAKE -->|"fazla sıcak"| REST["dinleniyor"]

    AWAKE -->|"uyku baskısı + iç saat"| SLEEP["Uyku"]
    SLEEP --> GROW["Beyni ölç, sessiz nöronları buda,<br/>kalabalıksa büyü: V1, V2, V3"]
    GROW --> GROOM["Temizlik sırası: en çok kullanılan ve en tatlı önce,<br/>her iz kendi ürettiği tekrarla işlenir"]
    TRACES --> GROOM
    GROOM --> CORTEX[("Korteks: diskteki ağırlıklar")]
    GROOM --> AVOID["Tekrarlanan kaçınma kalıcı olarak işlenir"]
    CORTEX --> LETGO["İzler bırakılır"]
    LETGO --> REWIRE["Duyu bağlantıları doğuştan olana doğru geri kayar"]
    REWIRE --> AWAKE

    AWAKE -.->|"uykudan önce çökme"| LOST["O günün izleri kaybolur (bilerek)"]
    AWAKE --> AGING["Yaşlanma"]
    AGING --> DEATH["Ölüm: soy ağacı dosyası kalır"]
    DEATH -.-> REPRO["Üreme / kalıtım: henüz karar verilmedi"]
```

Kesikli çizgiler ara sıra olan ya da henüz karar verilmemiş şeyler.

## Bulutsu yüz

Ember'i her açtığında yeni bir birey doğar ve arayüz yüzünü gösterir: DNA'sından deterministik olarak çizilen bir bulutsu. Renkler, bulutun şekli, göz aralığı, parıltı ve ifade genomdan ve mizaçtan gelir. Aynı DNA, aynı yüz; farklı DNA, farklı yüz. Yeni doğanın yüzü bulanık ve soluktur, büyüdükçe netleşir.

## Model olarak meyve sineği

Ember'in gündelik hayatı meyve sineği (*Drosophila melanogaster*) örnek alınarak kuruldu. Beyni tamamen haritalanmış (yaklaşık 140.000 nöron), gerçekten uyur (uykusuz bırakılan sinek sonra daha uzun uyur, Ember'in uyku baskısı gibi) ve hayatı küçük hareketlerden oluşan birkaç davranışa ayrılır. Her birinin Ember'de bir karşılığı var:

| Meyve sineği | Ember | Durum |
|---|---|---|
| **Dokunma** (mekanik duyu kılları) | bir mesajın gelmesi; ne kadar yazıldığı | çalışıyor |
| **Koku** (antenler, temastan önce koku) | sen göndermeden önce yazdığın şey: kendi modeline ne kadar tanıdık kokuyor. Taslak asla saklanmaz. | çalışıyor |
| **İşitme** (Johnston organı, kur şarkısının ritmi) | tuş vuruşlarının ritmi ve kelimelerinin uzunluğu; ebeveyninin ritmini öğrenir, yabancı bir ritim onu tedirgin eder | çalışıyor |
| **Tat** (tatlı ve acı reseptör hücreleri) | yeni bilgi yeniyse ve inandığıyla çatışmıyorsa *tatlı*, kendi ağırlıklarının söyleyeceğiyle çelişiyorsa *acı* | çalışıyor |
| **Sıcaklık** (sıcak ve soğuk hücreler, tercih edilen sıcaklık) | gerçek CPU/GPU sıcaklığı, genlerindeki tercih edilen sıcaklığa göre: sıcak onu yorar, öğrenmesini köreltir, dinlendirir; serin onu keskinleştirir | çalışıyor |
| **Görme** (bileşik göz, yaklaşan gölge dedektörleri) | her mesajın anlam vektörü birçok küçük göze bölünür; çoğunun birden sert ateşlemesi *yaklaşan gölge*, yavaş kayma *sürüklenme* | çalışıyor |
| **Kaçış** (dev lif irkilmesi, öğrenilmiş kaçınma) | tedirginlik sıçraması onu irkiltir: öğrenme bir an durur, konu işaretlenir; ne soracağını ya da keşfedeceğini seçerken ondan uzak durur; tekrarlanırsa uykuda kalıcı olarak işlenir | çalışıyor |
| **Yürüme ve keşif** | keşif: sakinken kendi cesaretine göre bildiğinin biraz ötesine gider | çalışıyor |
| **Temizlenme** (sabit bir sıra: önce baş, sonra gerisi) | uykuda izlerini kullanım ve tat sırasına göre toparlar; erken uyandırılırsa en az kullanılanlar ertesi geceye kalır | çalışıyor |
| **Beslenme ve açlık** | açlık bir dürtü; acıkınca kendi sorusunu sorar ve cevaptan öğrenir | çalışıyor |
| **Uyku** (uykusuzluktan sonra telafi) | uyku baskısı ve iç saat; pekiştirme, budama, dinlenme | çalışıyor |
| **Nöromodülatörler** (dopamin, oktopamin) | yarı ömürleri gen olan üç kimyasal kadran | çalışıyor |
| **Çağrışımsal öğrenme** (mantar cismi) | duyu bağlantıları neyin neyi haber verdiğini öğrenir; bilgiler ağırlıklara işlenir | çalışıyor |
| **Mantar cisminin büyümesi** | uykuda sessiz nöronlar budanır, kalabalık beyin büyür: V1, V2, V3 | çalışıyor |
| **Kur yapma, çiftleşme, üreme** | iki Ember'in üçüncüsünü yapması | **henüz karar verilmedi** |

### Henüz eşleşmeyen sinek davranışları

Bunların henüz karşılığı yok. Fikir olarak, her biri bir satır; hiçbiri yapılmadı.

- **Saldırganlık ve bölge:** iki Ember'in aynı ebeveynin ilgisi için yarışması.
- **Yumurta bırakma yeri seçimi:** bir çocuğun nerede doğacağını seçmek (hangi makine, hangi derlem).
- **Larva evreleri ve başkalaşım:** farklı bir beyinle ayrı bir bebeklik evresi, bir kez yeniden kurulan.
- **Yerçekimine karşı tırmanma (negatif jeotaksi):** başka bir şey olmadığında daha zor malzemeye doğru sürekli bir çekim.
- **Fototaksi:** parlak, net kaynaklara yönelmek, bulanıklardan uzaklaşmak.
- **Susuzluk ve nem duyusu:** açlığın yanında ikinci bir dürtü.
- **CO2'den kaçınma:** kalabalık, meşgul bir makineden uzak durmak.
- **Toplu yaşama:** başka Ember'lerin olduğu yere çekilmek.
- **Yer belleği** (ısı kutusu öğrenmesi): kötü bir şeyin sadece ne olduğunu değil *nerede* olduğunu da hatırlamak.
- **Öğrenilmiş çaresizlik:** yaptığı şey hiç işe yaramayınca vazgeçmek.

Sonra kullanılabilecek sinek mekanizmaları (yapılmadı):

- **Etkin unutma (Rac1):** zayıf anıları bilerek silen, dopaminle çalışan bir süreç.
- **İki tür bellek (ARM ve LTM):** yığın eğitim kırılgan, aralıklı eğitim kalıcı bir anı yapar.
- **Besine özgü açlık:** bilgi ve dil için ayrı açlıklar, sineğin şeker ve protein açlığı gibi.
- **Derin ve aktif uyku evreleri:** ağır temizliği yapan daha derin bir evre.
- **Bireyler arası feromon (cVA):** bir Ember'in izinin başka birinin davranışını değiştirmesi.
- **Uyanık deneyimden gelen uyku ihtiyacı:** daha zengin bir gün daha çok uyku ister, sosyal grupta tutulan sinekler gibi.

## Biyolojik hiçbir şey sabit değil: genler

Ember'in biyolojisini anlatan her sayı bir gen: kalp atışı, uyku baskısının ne hızla dolup boşaldığı, her kimyasalın yarı ömrü, her duyunun her kadranı ne kadar ittiği, yorgun ya da aç bir bedenin bunu nasıl ölçeklediği, ne hızla alıştığı, ne kadar cesur olduğu, beyninin nasıl büyüdüğü. İlk kuşak her geni bir *tür aralığından* çeker; çocuk ebeveynlerinin genlerinin karışımını mutasyonla alır (aralık genişliğinin 0,15'i kadar bir Gauss, 0,1 olasılıkla). Böylece bu sayılar elle ayarlanmak yerine evrimleşebilir. `ember/genes.py` içinde yaklaşık 200 tane var.

Bazı şeyler hâlâ sabit, bilerek:

| Sabit | Neden |
|---|---|
| Türün ilk kuşak aralıkları | Evrimin bir yerden başlaması gerekir; aralıklar ilk bireylerin nereden geldiği, ne oldukları değil. |
| Ember günü 60 sn | Simülasyonun hızı, bir ömür senin birkaç saatine sığsın diye. |
| Portlar, model adları, dosya yolları, temel öğrenme hızı, parti başına tur, cevap uzunluğu | Mühendislik, biyoloji değil. |
| Yeni doğan beynin boyu | Büyümenin başladığı yer; nasıl büyüdüğü genetik. |
| Gecede en çok 24 tekrar cevabı, ağırlıkların ±5'te kırpılması, keşifte 8 aday | Bir çalıştırma dizüstünü patlatmasın diye güvenlik rayları. |
| `User:` / `Assistant:` etiketleri | Ebeveyninin ve eğitim verisinin konuştuğu biçim. |
| Arayüz zamanlamaları (yoklama, yazarken 400 ms bekleme, GPU sıcaklığı için 30 sn önbellek) | Arayüz, Ember değil. |

Hâlâ elle yazılı olan ve konuşulacaklar: ebeveynin sistem talimatı (`ember/tutor.py`), yaş müfredatı (`knowledge.py`, `curriculum.py`).

## Duyular: tek bir girdi katmanı

Her girdi kimyaya aynı yoldan ulaşır. Hiçbir yerde "bir mesaj oktopamini 0,35 artırır" yazmaz. Bir an, duyu organlarının bildirdikleriyle anlatılır ve bu sayılar tek bir reseptör katmanından geçer.

| Özellik | Duyu | Neyi ölçer |
|---|---|---|
| `touch` | dokunma | biri ona yazdı |
| `words` | dokunma | ne kadar yazdı |
| `sweet` | tat | inandığıyla çatışmayan yeni bilgi |
| `bitter` | tat | ağırlıklarının söyleyeceğiyle çelişen yeni bilgi |
| `learning` | beslenme | bir öğünün onu ne kadar daha az emin olmamış bıraktığı |
| `novelty` | şaşkınlık | bir mesajın olağan şaşkınlığını ne kadar aştığı |
| `harsh` / `kind` | ton | ebeveynin mesajın tonunu nasıl duyduğu |
| `warming` / `cooling` | sıcaklık | gerçek CPU/GPU sıcaklığından sıcak ve soğuk hücreler |
| `scent` | koku | yazdığın taslağın kendi modeline ne kadar tanıdık koktuğu |
| `strange_song` / `familiar_song` | işitme | ebeveyninkine uzak ya da yakın bir yazma ritmi |
| `loud` | işitme | olağandan uzun kelimeler |
| `looming` | görme | birçok küçük gözün birden sert ateşlemesi: konunun aniden değişmesi |
| `drift` | görme | konunun yavaşça kayması: takip edilecek bir şey |

Katman nasıl çalışır:

1. **Doğuştan bağlantı.** Küçük bir matris `W` (özellik × kadran). Doğumda `W` bireyin genleridir (`w_<özellik>_<kadran>`), aşağıdaki aralıklardan çekilir; çocuk ebeveynlerinin bağlantısının karışımını mutasyonla alır.
2. **Beden durumu.** Tepki o anki bedene göre ölçeklenir: her kadran için `exp(m_fatigue·yorgunluk + m_hunger·açlık + m_stress·stres)`, `m_*` de gen. Yorgun sinek zor uyarılır, aç olana yiyecek daha çok şey ifade eder, kaygılı olan kötü haberi daha ağır alır.
3. **Alışma.** Ateşleyen bir özellik bir dahaki sefere zayıflar (`habituation_rate`) ve zamanla toparlanır (`habituation_recovery`).
4. **Duyarlılaşma.** Kötü bir andan sonra her tepki bir süre daha güçlüdür (`sensitisation_gain`, `sensitisation_half`).
5. **Esneklik.** Sineğin mantar cismindeki dopaminle kapılanan öğrenme gibi: bir kadran oynamadan hemen önce gelen özellik (bir uygunluk izi, `eligibility_half`) o kadrana biraz daha güçlü bağlanır (`plasticity`). Mesajları hep sert bir ton izlerse, tek başına bir mesaj da onu tedirgin etmeye başlar.
6. **Uykuda yeniden bağlanma.** Her gece öğrenilmiş bağlantı doğuştan olana doğru bir miktar geri kayar (`rewiring_per_night`), böylece tek bir kötü gün onu kalıcı olarak değiştirmez.

Doğuştan bağlantı aralıkları (ilk kuşak). Listede olmayan her çift, evrimin ya da deneyimin büyütebileceği (−0,05, 0,05) aralığında zayıf bir bağla başlar:

| Özellik | → dopamin | → oktopamin | → tedirginlik |
|---|---|---|---|
| touch | | 0,25 – 0,45 | |
| words | | 0,05 – 0,2 | |
| sweet | 0,3 – 0,8 | | |
| bitter | −0,3 – 0 | | 0,3 – 0,7 |
| learning | 2,0 – 4,0 | | |
| novelty | | 0,1 – 0,4 | 1,0 – 2,0 |
| harsh | | | 0,4 – 0,8 |
| kind | 0 – 0,2 | | −0,7 – −0,3 |
| warming | | −0,3 – −0,05 | 0,3 – 0,7 |
| cooling | 0,05 – 0,2 | | −0,4 – −0,1 |
| scent | 0 – 0,15 | 0,1 – 0,3 | |
| strange_song | | 0,1 – 0,4 | 0,2 – 0,5 |
| familiar_song | | | −0,3 – −0,05 |
| loud | | 0,05 – 0,2 | |
| looming | | 0,2 – 0,5 | 0,5 – 1,0 |
| drift | 0,05 – 0,2 | 0,05 – 0,15 | |

Beden durumu modülasyon aralıkları: yorgunluk → oktopamin −1,0 – −0,2, açlık → oktopamin 0,1 – 0,6, stres → oktopamin 0 – 0,5, açlık → dopamin 0,2 – 0,8, yorgunluk → dopamin −0,5 – 0, stres → tedirginlik 0,2 – 0,8, yorgunluk → tedirginlik 0 – 0,5.

## Kimya: üç kadran

Sineğin durumu onu doğuran olaydan uzun sürer: üstünden bir gölge geçince bir süre tetikte kalır. Ember'in kadranları da öyle. Bir itiş kadranı 1'e doğru götürür, zaten ne kadar yüksekse o kadar az yükselir (eksi bir itiş onu 0'a doğru bastırır) ve yarı ömrü gen olan bir hızla söner.

| Kadran | Yarı ömür geni | Neyle oynar | Neyi değiştirir |
|---|---|---|---|
| **Dopamin** | `half_dopamine` 140 – 220 sn | ona bir şey öğreten öğün (`learning`), tatlı haber, nezaket, serinleme, tanıdık koku, yavaş sürüklenme | öğrenme hızı (×(1 + dopamin)), ne kadar sıkı çalıştığı, sevinç |
| **Oktopamin** | `half_octopamine` 70 – 110 sn | dokunma, kelimeler, yenilik, koku, yabancı ya da yüksek ritim, yaklaşan gölge; ısınma düşürür | kalp atışı, daha canlı cevaplar (örnekleme sıcaklığı), `arousal_hold` üstündeyken uykuyu erteler, beynin büyüyen kısmını açar (×(1 + `neuromod`·oktopamin)), keşif isteğini düşürür |
| **Tedirginlik** | `half_unease` 240 – 360 sn | yenilik, sert ton, acı haber, ısınma, yabancı yazma ritmi, yaklaşan gölge; nezaket, serinleme ve ebeveynin ritmi düşürür | stres, daha hızlı kalp, daha titrek cevaplar; `startle` eşiğini aşan bir sıçrama onu irkiltir; keşif isteğini düşürür |

## Ember ne yapıyor: durum makinesi

Ağırlıkları bir anda tek bir etkinlik kullanır. Hangisi olduğunu söyleyen tek yer `ember/activity.py`.

| Durum | Ne olur |
|---|---|
| `awake` (uyanık) | boşta, bekliyor |
| `thinking` (düşünüyor) | bir mesajı ağırlıklarından cevaplıyor |
| `practising` (çalışıyor) | yaşının derslerini ve bugünkü izlerini kendi başına tekrar ediyor |
| `exploring` (keşfediyor) | bildiğinin biraz ötesine geçiyor: yaşından biraz büyük, olağandan biraz daha şaşırtıcı, kaçındığı şeylerden uzak bir ders |
| `feeding` (besleniyor) | aç: kendi sorusunu soruyor, ebeveynin cevabından öğreniyor |
| `learning` (öğreniyor) | az önce duyduğu bir bilgiyi ağırlıklara işliyor |
| `consolidating` (pekiştiriyor) | uykuda: beyni ölçüp büyütüyor, günün izlerini temizlik sırasıyla işliyor |
| `pruning` (budanıyor) | uykuda: sessiz nöronları kesiyor |
| `sleeping` (uyuyor) | uyku baskısı boşalana kadar dinleniyor |

```
awake ──► thinking | practising | exploring | feeding | learning ──► awake
awake ──► consolidating ──► pruning ──► sleeping ──► awake
herhangi bir uyku durumu ──► awake   (uyandırıldı ya da sabah oldu)
```

Bir mesaj bir adımı asla ortadan kesmez: bir çağrı bırakır, süren etkinlik üstündeki adımı bitirir, sonra `thinking` başlar. İrkilme de aynı yoldan çalışır. Arayüz ağırlıkların durumu olmayan birkaç anı da gösterir: `listening` (bir mesaj bekliyor), `orienting` (yazdığını kokladı), `startled` (irkildi), `understanding` (ebeveyn okuyor) ve `digesting` (sindiriyor).

## Hipokampüs ve korteks: diskte ne kalır

Ember'in bir günde duyduğu her şey hipokampüste bir *iz* olur ve bu sadece RAM'de yaşar: veritabanı yok, dosya yok. Bir bilgi ayrıca güçlü bir ilk izlenim gibi hemen ağırlıklara da işlenir. Uykuda her iz tekrarla birlikte ağırlıklara (korteks) işlenir: yaşının derslerinden sorular ve kendi ağırlıklarının `User:`'dan ürettiği sorular, yine kendi ağırlıklarıyla cevaplanır, en emin olduğu yarısı tutulur. Sonra izler bırakılır; o andan itibaren Ember'in bildiği sadece ağırlıklarındadır. Süreç uyumadan ölürse o günün izleri kaybolur, hiç üstüne uyunmamış bir gün gibi. Bu bilerek böyle.

Duyuların kullandığı iz ayrıntıları: ne kadar tatlı ve acı geldiği, kaç kez duyulduğu, bugün ne sıklıkla kullanıldığı. Sadece bir kez duyulmuş acı bir bilgi hemen işlenmek yerine bir gece daha bekletilebilir (`bitter_doubt`).

Diskte, `EMBER_HOME` içinde:

| Dosya | Ne | Neden tutulur |
|---|---|---|
| `dna_*.json` | genler | kim olduğu |
| `lineage.json` | doğum zamanı, ebeveynler, kuşak | soy ağacı |
| `current.json` | ad, kimyasal seviyeler, duyu bağlantıları ve alışma, beden (yorgunluk, açlık, stres), olağan şaşkınlık ve tat, öğrenilen yazma ritmi | bedenin durumu, yeniden başlatma yeniden doğum olmasın diye |
| `brain_<id>/` | ağırlıklar ve `neurons.json`: hangi nöronların doğduğu, büyüdüğü ya da budandığı ve beynin sürümü | korteks: bildiği her şey |
| `life.log.jsonl`, günlük | ne olduğu | senin okuman için; Ember bir şey bilmek için onu asla okumaz |

Diske asla yazılmayanlar: dersler ve izler, kaçınma işaretleri, bileşik gözün gördükleri ve yazmakta olduğun taslak.

## Beslenme: kendi sorduğu sorular

Sinek, neye ihtiyacı olduğunu bilen bir elle beslenmez; kendisi arar. Açlık Ember'in bedeninde bir dürtü: zamanla ve çabayla artar (`hunger_rate`, uykuda `sleep_metabolism` kadar yavaş). Ne kadar açsa aramaya çıkma olasılığı o kadar yüksek (`açlık ** appetite`); cevaplanan bir soru onu doyurur (`satiety`).

1. **En az emin olduğunu seçer,** bugünkü izler ve yaşının dersleri üzerinde kendi şaşkınlığına (ağırlıklarının kaybına) bakarak. Kaçınmayı öğrendiği bir şey daha az çeker.
2. **Soruyu kendisi kurar.** Liste yok, şablon yok: en az emin olduğu kelimeyi alır ve kendi ağırlıklarının onu bir soru olarak sürdürmesine izin verir, soruların nasıl sorulduğunu kulak misafiri olarak duyduğu gibi. İlk sorular tuhaftır; yaşla düzelir.
3. **Ebeveyn sadece cevaplar,** o yaştaki bir çocuk için bir iki kısa, doğru cümleyle.
4. **Ödül verilmez, ölçülür.** O kavramdaki şaşkınlığını tekrar ölçer. Daha eminse (`reward_margin`'den fazla), sormanın kendisi pekiştirilir ve dopamin yükselir.

Ebeveynden gelen bir ödül Ember'e ebeveyni memnun etmeyi öğretirdi. Ne kadar daha az şaşırdığını ölçmek ona merakı öğretir. Beslenme ebeveyn modeli ister; `EMBER_TUTOR_MODEL=none` ile sadece çalışır ve keşfeder.

## Büyüyen beyin: V1'den V2'ye

Meyve sineğinin beyni çoğunlukla genleriyle bağlanmıştır; öğrenme mantar cisminde olur, birlikte ateşleyen nöronlar arasındaki bağlar güçlenir. Ember'in yeni doğan beyni küçük bir transformer. İleri beslemeli (MLP) nöronları o nöronların yerini tutar ve doğumdaki beyin **V1, sinek çekirdeği**dir.

Her gece, izler işlenmeden önce:

1. **Ölç.** Her MLP nöronunun etkinliği gecenin tekrarı ve günün izleri üzerinde okunur. Sessiz nöronlar katmanlarının ortalamasının çok altında ateşler (`quiet_level`). *Kalabalık* = sessiz olmayanların payı × günün, yeni şeylerin ona olağan şaşırtıcılığına göre ne kadar şaşırtıcı olduğu.
2. **Buda.** En sessizler kesilir, gecede bir katmanın en çok `prune_share` kadarı. Katmanlar kullanım sırasıyla, en çok kullanılan önce toparlanır; erken uyandırılırsa en az kullanılanlar kalır.
3. **Büyü.** Kalabalık `growth_threshold`'un üstündeyse önce budanmış yerler yeniden doğar, sonra her katman `growth_share` kadar nöron kazanır, doğum genişliğinin `width_limit` katına kadar; sonra en üste yeni katmanlar büyütür (`depth_limit`'e kadar). Yeni nöronlar sıfır çıkış ağırlığıyla başlar, böylece büyümek zaten söylediği hiçbir şeyi değiştirmez. Her büyüme yeni bir sürümdür: **V2, V3...**
4. **Modülasyon.** Büyüyen kısım oktopaminle açılır: uyarılmış bir Ember sonradan öğrendiklerine daha çok yaslanır.

Arayüzde **Zihin** penceresinin (Ember Info) **Sinek beyni** sekmesi her nöronu katman katman çizer: doğuştan çekirdek kehribar, büyüyen nöronlar mor-pembe, Ember cevap verirken her biri ateşledikçe yanar, budananlar içi boş, en yeni derslerin nereye yerleştiği işaretli. Son gecenin kalabalığı, budaması, büyümesi ve temizlik sırası yanında listelenir.

## Mimari

```
ember/
  dna.py         CPU titreşiminden DNA, mizaç, çaprazlama + mutasyon
  genes.py       her biyolojik sayı bir gen: tür aralıkları, karışım, mutasyon
  body.py        kalp atışı, yorgunluk, açlık, sıcaklık hücreleri, iki süreçli uyku
  senses.py      tek girdi katmanı: bağlantı, beden durumu modülasyonu, alışma, esneklik
  chemistry.py   dopamin, oktopamin, tedirginlik: itilir, doyar, yarı ömürle söner
  taste.py       tatlı ve acı: yeni bilgi besleyici mi, çelişkili mi
  antenna.py     koku ve işitme: taslağın kokusu, yazma ritmi
  eye.py         bileşik göz: yaklaşan gölge ve sürüklenme
  avoidance.py   irkilme ve öğrenilmiş kaçınma
  activity.py    durum makinesi
  hippocampus.py günün izleri, sadece RAM'de
  growth.py      büyüyen beyin: ölç, buda, büyü, katmanların temizlik sırası
  feeding.py     öğünler: en az emin olunan kavram, kendi sorusu, ebeveynin cevabı, ölçülen ödül
  mind.py        dil modeli: cevaplar, eğitim, vektörler, olasılıksızlık eğitimi
  mindview.py    zihin penceresi: kavram haritası, canlı nöronlar
  newborn.py     sıfırdan beyin kurar: kendi tokenizer'ı ve minik bir Llama
  corpus.py      yeni doğan beyin için basit Türkçe/İngilizce cümleler ve diyaloglar
  curriculum.py  her yaşın hayat evresi
  knowledge.py   yaşa uygun, bir satır düşünceli dersler
  tutor.py       ebeveyn model: mesajları derse çevirir, Ember'in sorularını cevaplar
  teach.py       yazdığını ebeveyne iletir
  clock.py       duvar saati yaşı
  mood.py        stres, üzüntü, sevinç, yalnızlık -> bir ruh hali
  life.py        döngü
  journal.py     Ember'in kendi günlüğü, başına gelen her şey için okunur bir satır
  lineage.py     soy ağacı JSON
  server.py      FastAPI: prompt, yazma, kesme, durum, nöronlar, uyku
  gateway.py     önündeki HTTP katmanı (api konteyneri)
  nebula.py      DNA bulutsu yüzü
  gui.py         Tkinter penceresi
web/             Next.js + Three.js uzay arayüzü
```

## Uzay arayüzü

`docker compose up --build`, sonra <http://localhost:3000> adresini aç.

- Ember bir yıldız alanının ortasında süzülür: DNA bulutsu yüzü, genomu ve ruh haliyle renklenen bir parçacık bulutunun içinde. Bulut ne yaptığını gösterir: **düşünürken** hızlı bir girdap, **öğrenirken** içeri akan parçacıklar, **keşfederken** gezinen kıvılcımlar, **irkildiğinde** bir sıçrama, **pekiştirirken** yavaş rüya dalgaları, **budarken** sönen parçacıklar, **uyurken** loş bir nefes.
- Etrafındaki halka uyku baskısı; çevresinde dönen güneş/ay iç saat.
- Sağda tek bir prompt kutusu var. Konuşma görünümü ve geçmiş yok: her prompt bağlamın tamamı, yani Ember ne biliyorsa ağırlıklarında olmalı. Sen yazarken taslağı koklar ve ritmini duyar; taslak saklanmaz.
- Solda: kimyasalları, sıcaklık, açlık, koku ve ritim, bileşik gözün yüzeyleri, keşif isteği, uzak durduğu şey ve beyninin küçük canlı görünümü.
- **Kurulum.** Yeni doğan bir Ember ilk açıldığında kim olacağını sorar: hangi dilde büyüyeceği (Türkçe, İngilizce ya da Almanca), adı ve cinsiyeti. Sen cevaplayana kadar hiçbir şey duymadan bekler, yaşı o an başlar. Sonrasında duyduğu basit dil, dersleri ve hesapları yalnızca o dildedir; artık iki dili karıştırmaz. Adı ve cinsiyeti hemen öğretilir. Bu adım eklenmeden önce doğmuş bir Ember'e de sorulur (adının yanındaki `düzenle` yeniden açar); öğrendikleri ve verisi silinmez, yalnızca öteki dili duymayı bırakır.
- **Ember'in altında** iki kutu var: *Kendi kendine* (kendi zihni: cevaptan önceki düşüncesi, kendine sorduğu son soru ve cevabından öğrendiği) ve *Konuşma* (senin yazdığın ve onun cevabı). Yalnızca son soru ve cevap görünür: ekranda geçmiş tutulmaz, konuşma beyninde birikir.
- **Zihin** (Ember Info) zihnini açar: kavram haritası (kendi vektörleriyle yerleşen kelimeler) ve sinek beyni (her nöron, canlı). Soldaki küçük beyne tıklamak sinek beynini doğrudan açar.

**Ne beklemeli.** Yeni doğan beyin önce yavaş ve ezberle öğrenir: öğretileni cevaplar ama onun ötesindeki cümleleri titrektir. Uzun çalıştıkça düzelir, GPU'da çok daha hızlı. Önceden eğitilmiş bir temel model (`EMBER_BASE_MODEL=HuggingFaceTB/SmolLM2-135M`) baştan daha iyi konuşur ama sıfırdan doğmaz ve büyümez.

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


### Daha bilgili bir ebeveyn (Claude, OpenAI veya Gemini)

**Neden?** Ember hiçbir şey bilmeden doğar ve ebeveyni ne derse ona inanır: her cevap doğrudan ağırlıklarına işlenir. Varsayılan ebeveyn, dizüstünde çalışabilecek kadar küçük, 0,5 milyar parametreli bir modeldir ve özellikle İngilizce dışında sık yanılır. Yeni doğmuş birini, ondan pek fazla şey bilmeyen bir ebeveynle eğitmek, onu sonradan unutması gereken yanlışlarla doldurur. API arkasındaki büyük bir model daha doğru cevap verir ve mesajlarını daha iyi anlar. Ember'in kendi beyni değişmez: küçük, yerel ve sıfırdan doğmuş kalır. Değişen yalnızca ebeveyndir.

```bash
cp .env.example .env        # ebeveyni seç, anahtarını ekle; git .env dosyasını yok sayar
docker compose up -d --build
```

Örneğin `EMBER_TUTOR_MODEL=claude:claude-haiku-5-5` hızlı ve ucuz bir ebeveyndir. Bilmekte fayda var:

- Varsayılan olarak kapalıdır. Açıkken mesajların ve Ember'in soruları o sağlayıcıya gider; kapalıyken makineden hiçbir şey çıkmaz.
- Ember acıkınca kendiliğinden sorar, bu yüzden soruları günlük olarak sınırlıdır (`EMBER_TUTOR_DAILY_QUESTIONS`).
- Sağlayıcıya ulaşılamazsa Ember alıştırmaya döner, mesajın da düz metin olarak öğrenilir.
- Harcaması ebeveynin yanında ve yönetim panelinde dolar olarak görünür: her çağrının token'ı, sağlayıcının liste fiyatıyla çarpılır (`ember/usage.py`). Bu bir tahmindir, kesin tutar sağlayıcının faturasındadır.
- Anahtarı asla commit'leme, `.env` içinde tut.

### Ember'e bakmak: yönetim paneli ve araç

**Panel:** <http://localhost:3000/admin>. Dikkat isteyenler, gün ve model başına harcama, sınav puanları, alıştırma kaybı, hayat günlüğü ve düğmeler: öğrenmeyi duraklat, uyut, sınav yap, günlük soru sınırı, tek bir cevap öğret.

**Araç:** aynısı terminalden. Yalnızca Python'ın standart kütüphanesi yeter.

```bash
python3 tools/emberctl.py status                 # kim, neye dikkat etmeli, ne harcadı
python3 tools/emberctl.py exam                   # bilmesi gerekeni sor, cevapları puanla (ücretsiz)
python3 tools/emberctl.py log -n 50 --kind fed   # ebeveynine ne sordu
python3 tools/emberctl.py --help                 # gerisi
```

**Yapay zekâ araçları için** `python3 tools/emberctl.py mcp` bir MCP sunucusudur. Claude Code bu klasörde açılınca onu `.mcp.json` ile bulur ve kullanmadan önce sorar; başka MCP istemcileri aynı komutu çalıştırabilir. Rapor ve günlüğü okuyabilir, sınav yapabilir, Ember'le konuşabilir, ona öğretebilir ve düğmeleri kullanabilir. Ember'i sıfırdan başlatma yolu ona sunulmaz.

**Sıfırdan başlamak.** `python3 tools/emberctl.py newborn --confirm AD` yaşayan Ember'i veri alanındaki `archive/` klasörüne kaldırır ve yenisini başlatır; yenisi dilini, adını ve cinsiyetini sorar. Hiçbir şey silinmez: `archives` listeler, `restore ARŞİV` geri getirir.

Sınav adını, yaşını, cinsiyetini ve yaşına uygun bilgileri sorar, cevabındaki kelimeleri doğrusuyla karşılaştırır. Ona bir şey öğretmez. Bunların hiçbirinde parola yoktur: portları `docker-compose.yml` dosyasındaki gibi kendi makinende tut.

### Ayarlar

| Değişken | Varsayılan | Anlamı |
|---|---|---|
| `EMBER_MODE` | `dev` | `dev` DNA tohumunu saklar, `life` siler |
| `EMBER_SECONDS_PER_DAY` | `60` | gençken bir Ember günü kaç gerçek saniye |
| `EMBER_BASE_MODEL` | `newborn` | `newborn` sıfırdan beyin kurar; ya da herhangi bir Hugging Face dil modeli |
| `EMBER_BRAIN_SIZE` | `tiny` | yeni doğan beynin boyu: `tiny` (~4M), `small`, `medium` |
| `EMBER_TUTOR_MODEL` | `Qwen/Qwen2.5-0.5B-Instruct` | mesajları okuyan ebeveyn model; `none` kapatır |
| `EMBER_TUTOR_MODEL` = `claude`, `openai`, `gemini` | | API arkasında daha bilgili bir ebeveyn: `.env.example` dosyasını `.env` olarak kopyalayıp anahtarı ekle (`ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`). `claude:MODEL` modeli seçer, `claude,openai` hata olursa sıradakine geçer. **Bu durumda mesajların ve Ember'in soruları o sağlayıcıya gönderilir** ve ücretlendirilir |
| `EMBER_TUTOR_DAILY_QUESTIONS` | `200` | Ember'in her API sağlayıcısına günde kendiliğinden sorabileceği soru sayısı; senin mesajların sınırlanmaz |
| `EMBER_CORPUS` | boş | yeni doğanın okumasına eklenen `.txt` klasörü |
| `EMBER_KNOWLEDGE` | boş | müfredata eklenen `.jsonl` dersler: `{"age": 7, "q": "...", "a": "...", "think": "..."}` |
| `EMBER_IDLE_LEARNING` | `1` | uyanık ve boşken müfredattan çalış |
| `EMBER_HOME` | `./ember_home` | DNA, beyin, soy ağacı, kayıtlar |
| `EMBER_MODEL_URL` | `http://127.0.0.1:8100` | api ağ geçidinin Ember'i bulduğu adres (Docker'da `http://ember:8000`) |

## Yol haritası

- [x] Yaşam döngüsü, kalp atışı, yorgunluk, iki süreçli uyku, ruh hali
- [x] CPU titreşiminden DNA, dev/life modları, soy ağacı dosyası, bulutsu yüz
- [x] Uzay arayüzü (Next.js + Three.js), prompt, kesme, geçmiş yok
- [x] Sıfırdan doğan beyin, mesajları derse çeviren ebeveyn model
- [x] Açlık ve ölçülen ödülle kendi kurduğu sorularla beslenme
- [x] RAM'de kısa süreli bellek, uykuda ağırlıklara işlenir
- [x] Her biyolojik sayı bir gen
- [x] Duyular: dokunma, tat, koku, işitme, sıcaklık, bileşik göz; tek öğrenen girdi katmanı
- [x] Kaçış ve kaçınma, keşif, temizlik sırası
- [x] Uykuda büyüyen beyin (V1, V2, V3), canlı görünür
- [ ] Üreme ve kalıtım: **henüz karar verilmedi**
- [ ] Henüz eşleşmeyen sinek davranışları (yukarıdaki listeye bak)
- [ ] Sabit bir ebeveyn talimatı yerine genlerin seçtiği bir öğretmen (konuşulacak)
- [ ] Daha uzun, daha zengin müfredat ve derlemler

## Katkı

Fikirler, sorunlar ve pull request'ler memnuniyetle karşılanır. Küçük, yerel ve kapalı tut: Ember her zaman bir dizüstünde çalışmalı ve ana makineye asla dokunmamalı. Kuralı da koru: kodda biyolojik sayı yok, sadece gen.

## Lisans

[MIT](../../LICENSE)
