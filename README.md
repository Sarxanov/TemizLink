# TəmizLink

Linki paylaşmazdan əvvəl içindəki izləmə hissələrini silən və **nəyi niyə sildiyini göstərən** kiçik CLI aləti.

## Niyə lazımdır?

Paylaşdığın linkdə reklam klik ID-si, kampaniya etiketi və ya paylaşım kodu ola bilər. Belə kodlar linkin haradan gəldiyini izləməyə imkan verir, bəzən isə onu paylaşan hesabla əlaqələndirə bilər.

```
https://youtu.be/abc123?si=XyZ&t=42
                        ^^^^^^ izləmə   ^^^^ lazımlı (qalır)
```

## Xüsusiyyətlər

- Tamamilə lokal işləyir, heç bir sorğu göndərmir.
- Əlavə kitabxana tələb etmir.
- Mətnin içindəki bütün linkləri bir dəfəyə təmizləyir.
- Google, Facebook, Instagram, YouTube, Reddit, VK və Steam yönləndiricilərindən əsl linki çıxarır.
- Uzun Amazon məhsul linkini `/dp/KOD` formasına salır.
- İmzalanmış linklərə (məsələn, S3) toxunmur.
- Silinəcək heç nə yoxdursa, linki dəyişmir.

## Tələblər

Python 3.9 və ya daha yeni.

## İstifadə

```bash
python3 temizlink.py "https://youtu.be/abc123?si=XyZ&t=42"
```

```
  - si: YouTube paylaşım izləməsi
https://youtu.be/abc123?t=42
```

Mətn faylını təmizləmək (hesabat ekrana, nəticə yeni fayla):

```bash
python3 temizlink.py < mesaj.txt > temiz.txt
```

Linki həmişə dırnaq içində yaz, yoxsa terminal `&` işarəsini əmr kimi başa düşər.

## Nələr silinir?

| Harada | Parametrlər |
|---|---|
| Hər yerdə | `utm_*`, `gclid`, `fbclid`, `msclkid`, `igsh`, `mc_eid`, `_ga` və s. |
| YouTube | `si`, `feature`, `pp` |
| Spotify | `si` |
| TikTok | `_t`, `_r`, `sender_device` və s. |
| X / Twitter | `s`, `t` |
| LinkedIn, Reddit | paylaşım və izləmə parametrləri |
| Amazon | `tag`, `ref`, `qid` və s. |

Tam siyahı `temizlink.py` faylındakı `GLOBAL` və `SITE` lüğətlərindədir.

## Yeni qayda əlavə etmək

```python
SITE["example.com"] = _group("Example izləməsi", "abc xyz")
```

Bu sətri `SITE` lüğətindən sonra yaz və test əlavə et.

## Testlər

```bash
python3 -m unittest -v
```

## Məhdudiyyətlər

- **Anonimlik aləti deyil:** IP ünvanını, cookie-ləri və brauzer barmaq izini gizlətmir.
- Yalnız siyahıdakı parametrləri tanıyır.
- Qısa linkləri (`bit.ly`, `vm.tiktok.com`) açmır, onların içindəki izləməni görə bilmir.
- Linkin yoluna yazılmış şəxsi kodları (Amazon-dan başqa) silmir.
- Parametri silinən link nadir hallarda fərqli işləyə bilər. Vacib linki göndərməzdən əvvəl yoxla.

## Planlar

- [ ] Qaydaları ayrıca JSON faylına çıxarmaq
- [ ] Android "Share" menyusu
- [ ] İngilis dilində interfeys

## Töhfə

Təmizlənməyən link tapsan, issue aç. Linkdəki şəxsi kodları uydurma dəyərlərlə əvəz et.
