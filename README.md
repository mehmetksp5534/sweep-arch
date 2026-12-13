# Sweep

**Arch tabanlı Linux dağıtımları için geliştirilmiş, güvenli ve kullanıcı kontrollü bir sistem temizleme aracı.**

Sweep, zamanla sistemde biriken gereksiz dosyaları, önbellekleri ve geçici verileri yöneterek disk alanını daha verimli kullanmayı amaçlayan bir Python CLI aracıdır.

Amacı yalnızca disk kullanımını analiz etmek değil; hangi verilerin temizlenmeye uygun olduğunu belirlemek, kullanıcıya şeffaf bir temizlik planı sunmak ve güvenli temizlik işlemlerini kolaylaştırmaktır.

Sweep, kullanıcı kontrolünü ön planda tutar. Kişisel dosyaların korunması, temizlik öncesinde nelerin silineceğinin gösterilmesi ve işlemlerin açık kullanıcı onayıyla gerçekleştirilmesi temel tasarım ilkeleridir.

> **Geliştirme aşaması:** Tarama modülü tamamlandı. Temizlik modülü henüz geliştirilmedi; mevcut sürüm dosyalar üzerinde herhangi bir silme işlemi gerçekleştirmez.

## Temel İlkeler

- **Güvenlik:** Kullanıcının kişisel dosyalarını korumak önceliklidir.
- **Kullanıcı kontrolü:** Temizlik işlemleri kullanıcı onayı olmadan gerçekleştirilmemelidir.
- **Şeffaflık:** Temizlik öncesinde hangi dosyaların etkileneceği açıkça gösterilmelidir.
- **Seçici temizlik:** Bütün önbellekleri veya dizinleri ayrım yapmadan silmek yerine, her kategori kendi kurallarına göre değerlendirilmelidir.
- **Hata yönetimi:** Erişim izni olmayan dosyalar ve başarısız işlemler raporlanmalıdır.

## Mevcut Özellikler

### Sistem Taraması

Sweep şu anda aşağıdaki kategorilerde dosya ve disk kullanım analizi gerçekleştirebilir:

| Kategori | Açıklama |
|---|---|
| Pacman Package Cache | Pacman paket önbelleği |
| User Cache | Kullanıcı önbellek dizinleri |
| System Logs | Sistem günlükleri |
| Temporary Files | Geçici dosyalar |
| Thumbnail Cache | Küçük resim önbelleği |
| Browser Cache | Tarayıcı önbelleği |

Tarama sonuçlarında şu bilgiler gösterilir:

- Bulunan dosya sayısı
- Toplam dosya boyutu
- Erişim sağlanamayan dosyalar
- Kategori bazında tarama durumu

Sweep, tarama sırasında dosyaları silmez veya değiştirmez. Yalnızca mevcut durumu analiz eder. Tarama sonuçlarında erişim izni olmayan bazı konumlar bulunabilir; bunlar hata veya kısmi tarama olarak raporlanır.

## Geliştirme Planı

Sweep aşamalı olarak geliştirilmektedir.

- [x] Proje altyapısının oluşturulması
- [x] CLI arayüzünün hazırlanması
- [x] Sistem bilgilerinin alınması
- [x] Tarama modülünün geliştirilmesi
- [x] Hata yönetimi ve erişim kontrolleri
- [x] Tarama modülü için otomatik testler
- [ ] Temizlik adaylarının belirlenmesi
- [ ] Temizlik öncesi plan ve önizleme sistemi
- [ ] Kullanıcının kategori ve dosya seçebilmesi
- [ ] Onaylı temizlik işlemleri
- [ ] Arch tabanlı dağıtımlar için temizlik entegrasyonları
- [ ] Ayarlar ve hariç tutulan dizinlerin yönetimi

*Tamamlanmamış özellikler geliştirme sürecinde eklenecektir.*

## Kurulum

Sweep şu anda geliştirme aşamasındadır. Kaynak kodunu indirerek yerel ortamınızda çalıştırabilirsiniz.

### Gereksinimler

- Arch Linux veya Arch tabanlı bir dağıtım
- Python 3
- pip

### Kaynak Kodunu İndirme

```bash
git clone https://github.com/mehmetksp5534/sweep-arch.git
cd sweep-arch
```

### Sanal Ortam Oluşturma

```bash
python -m venv .venv
```

Sanal ortamı etkinleştirin.

**Bash / Zsh:**

```bash
source .venv/bin/activate
```

**Fish:**

```fish
source .venv/bin/activate.fish
```

### Bağımlılıkları Yükleme

```bash
pip install -e .
```

## Kullanım

Kurulum tamamlandıktan sonra Sweep terminal üzerinden çalıştırılabilir.

### Sistem Bilgileri

```bash
sweep info
```

Sistem hakkında temel bilgileri görüntüler.

### Sistem Taraması

```bash
sweep scan
```

Tanımlanmış kategorileri tarar ve sonuçları terminalde gösterir.

> **Not:** Mevcut sürümde `sweep scan` yalnızca analiz yapar. Herhangi bir dosya silmez.

## Testler

Proje, `pytest` kullanılarak test edilmektedir.

Testleri çalıştırmak için:

```bash
pytest -v
```

Mevcut testler; tarama davranışlarını, dosya boyutu hesaplamalarını, sembolik bağlantıları, yinelenen dosya referanslarını ve hata yönetimini kapsar.

## Teknolojiler

- **Python** — Ana programlama dili
- **Typer** — Komut satırı arayüzü
- **Rich** — Terminal çıktıları ve görsel arayüz
- **PyYAML** — YAML yapılandırma desteği
- **Pytest** — Otomatik testler

## Lisans

Bu proje [LICENSE](LICENSE) dosyasında belirtilen lisans koşulları altında yayımlanmıştır.

## Geliştirici

**Mehmet**

- GitHub: [@mehmetksp5534](https://github.com/mehmetksp5534)
- Proje deposu: [sweep-arch](https://github.com/mehmetksp5534/sweep-arch)
