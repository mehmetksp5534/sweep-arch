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

---

# English

**A safe, user-controlled system cleaning tool for Arch-based Linux distributions.**

Sweep is a Python CLI utility designed to help manage unnecessary files, caches, and temporary data that accumulate over time, with the goal of using disk space more efficiently.

Its purpose is not limited to analyzing disk usage. Sweep aims to identify data that may be suitable for cleanup, present a transparent cleanup plan, and make cleanup operations safer and easier to manage.

User control is a core design principle. Protecting personal files, showing what would be affected before cleanup, and requiring explicit user approval are central to the project's approach.

> **Development status:** The scanning module is complete. The cleaning module has not been implemented yet; the current version does not delete any files.

## Core Principles

- **Safety:** Protecting the user's personal files comes first.
- **User control:** Cleanup operations should never run without user approval.
- **Transparency:** Sweep should clearly show which files would be affected before cleanup.
- **Selective cleanup:** Instead of indiscriminately deleting entire cache directories, each category should be evaluated according to its own rules.
- **Error handling:** Inaccessible files and failed operations should be reported.

## Current Features

### System Scanning

Sweep can currently analyze files and disk usage in the following categories:

| Category | Description |
|---|---|
| Pacman Package Cache | Pacman package cache |
| User Cache | User cache directories |
| System Logs | System log files |
| Temporary Files | Temporary files |
| Thumbnail Cache | Thumbnail cache |
| Browser Cache | Browser cache |

Scan results include:

- Number of files found
- Total file size
- Inaccessible files
- Scan status for each category

Sweep does not delete or modify files while scanning. It only analyzes the current state of the selected locations. Some locations may be inaccessible due to permission restrictions; these are reported as errors or partial scan results.

## Roadmap

Sweep is being developed incrementally.

- [x] Project structure and initial setup
- [x] CLI interface
- [x] System information collection
- [x] Scanning module
- [x] Error handling and permission checks
- [x] Automated tests for the scanning module
- [ ] Cleanup candidate identification
- [ ] Cleanup plan and preview
- [ ] User selection of categories and files
- [ ] User-approved cleanup operations
- [ ] Cleanup integrations for Arch-based distributions
- [ ] Settings and excluded-directory management

*Features that are not yet implemented will be added during development.*

## Installation

Sweep is currently under development. You can clone the source code and run it locally.

### Requirements

- Arch Linux or an Arch-based distribution
- Python 3
- pip

### Clone the Repository

```bash
git clone https://github.com/mehmetksp5534/sweep-arch.git
cd sweep-arch
```

### Create a Virtual Environment

```bash
python -m venv .venv
```

Activate the virtual environment.

**Bash / Zsh:**

```bash
source .venv/bin/activate
```

**Fish:**

```fish
source .venv/bin/activate.fish
```

### Install Dependencies

```bash
pip install -e .
```

## Usage

Once installed, Sweep can be run from the terminal.

### System Information

```bash
sweep info
```

Displays basic information about the system.

### System Scan

```bash
sweep scan
```

Scans the configured categories and displays the results in the terminal.

> **Note:** In the current version, `sweep scan` only performs analysis. It does not delete any files.

## Tests

The project uses `pytest` for automated testing.

Run the tests with:

```bash
pytest -v
```

The current test suite covers scanning behavior, file-size calculations, symbolic links, duplicate file references, and error handling.

## Technologies

- **Python** — Main programming language
- **Typer** — Command-line interface
- **Rich** — Terminal output and presentation
- **PyYAML** — YAML configuration support
- **Pytest** — Automated testing

## License

This project is distributed under the terms specified in the [LICENSE](LICENSE) file.

## Developer

**Mehmet**

- GitHub: [@mehmetksp5534](https://github.com/mehmetksp5534)
- Repository: [sweep-arch](https://github.com/mehmetksp5534/sweep-arch)
