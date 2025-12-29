# BDHA Danışmanlık - Kurumsal Web Sitesi PRD

## Problem Statement
BDHA Danışmanlık için bdhadanismanlik.com referans alınarak kurumsal İnsan Kaynakları ve Personel Temini web sitesi oluşturulması.

## User Personas
- **İşletme Sahipleri/Yöneticiler**: Personel ihtiyacı olan firmalar
- **İK Yöneticileri**: Dış kaynak personel hizmeti arayan profesyoneller
- **İş Arayanlar**: Kariyer fırsatları arayan adaylar

## Core Requirements (Static)
1. Kurumsal web sitesi - modern, soft renkler
2. Personel Temini, Bordrolama, İK Danışmanlığı, Eğitim, İSG hizmetleri
3. Blog/Haberler bölümü
4. Kariyer/İş başvuru formu
5. İletişim formu
6. Referanslar bölümü

## What's Been Implemented (December 2024)
- ✅ Ana sayfa: Hero, hizmet özeti, istatistikler, referanslar carousel
- ✅ Hizmetler sayfası: 5 detaylı hizmet kartı
- ✅ Hakkımızda: Misyon/vizyon, değerler, timeline
- ✅ Blog: Liste ve detay sayfaları, kategori filtreleme
- ✅ Kariyer: Açık pozisyonlar, başvuru formu (MongoDB kayıt)
- ✅ İletişim: Form, harita, SSS (MongoDB kayıt)
- ✅ Responsive tasarım (mobil hamburger menü dahil)
- ✅ Backend API: Contact, Career, Blog, References CRUD

## Tech Stack
- **Frontend**: React + Tailwind CSS + Shadcn/UI
- **Backend**: FastAPI + Motor (Async MongoDB)
- **Database**: MongoDB
- **Design**: Soft Teal (#2A9D8F), Soft Coral (#E76F51), Warm White (#FDFBF7)

## Prioritized Backlog

### P0 (Critical) - Completed
- [x] Tüm sayfalar ve navigasyon
- [x] Formlar ve API entegrasyonu

### P1 (High)
- [ ] E-posta bildirim entegrasyonu (form gönderimlerinde)
- [ ] Admin paneli (blog yönetimi, başvuru görüntüleme)
- [ ] SEO optimizasyonu (meta tags, sitemap)

### P2 (Medium)
- [ ] Blog yazı ekleme/düzenleme arayüzü
- [ ] Referans logo yükleme
- [ ] Çoklu dil desteği (EN)

### P3 (Low)
- [ ] Canlı chat entegrasyonu
- [ ] Newsletter abonelik
- [ ] Google Analytics entegrasyonu

## Next Tasks
1. Admin paneli oluşturma
2. E-posta bildirim sistemi (Resend veya SMTP)
3. SEO meta tags ve sitemap.xml
