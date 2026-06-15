# Busy Demo API — Full Backend Analysis

## 1. Ümumi Məlumat

| Başlıq | Cavab |
|---|---|
| Framework | Django 5.x + Django REST Framework |
| Auth | SimpleJWT (access 15 dəq, refresh 7 gün, rotate + blacklist) |
| Database | SQLite3 |
| Docs | drf-spectacular (Swagger: `/api/docs/`, Redoc: `/api/redoc/`) |
| CORS | Bütün originlər açıq (`CORS_ALLOW_ALL_ORIGINS = True`) |
| Pagination | PageNumberPagination, səhifədə 10 nəticə |
| Custom User | `accounts.CustomUser` — email ilə login |
| Pulsuz iş limiti | 5 vakansiya (FREE_JOBS_LIMIT) |

---

## 2. Project Strukturu

```
busy-django-backend/
├── accounts/        # İstifadəçi qeydiyyatı, profili, JWT auth
├── jobs/            # Vakansiyalar, kateqoriyalar, müraciətlər
├── companies/       # Şirkət profilləri
├── jobseekers/      # İşaxtaran profilləri
├── blog/            # Bloq məqalələri
├── professions/     # Peşə lüğəti
├── contact/         # Əlaqə forması
├── pricing/         # Tarif planları və sifarişlər
├── headhunting/     # Headhunting sorğuları
├── stats/           # Statistikalar
├── core/            # Settings, əsas URL konfiqurasiyası
├── manage.py        # Django CLI giriş nöqtəsi
├── media/           # Yüklənən fayllar (şəkillər, SVQ-lər)
├── db.sqlite3       # Məlumat bazası
└── pyproject.toml   # Python asılılıqları
```

---

## 3. App-by-App Analiz

### 3.1 `accounts` — İstifadəçi İdarəetməsi

**Model: `CustomUser(AbstractUser)`**

| Field | Tip | Qeyd |
|---|---|---|
| `email` | EmailField | `unique=True`, login üçün istifadə olunur |
| `username` | CharField | AbstractUser-dan miras, REQUIRED_FIELDS-da |
| `password` | CharField | Hash-lənmiş şifrə |
| `role` | CharField(20) | `jobseeker` (işaxtaran) / `employer` (işəgötürən) |
| `phone` | CharField(20) | blank=True |
| `avatar` | ImageField | `upload_to="avatars/"`, nullable |
| `free_jobs_used` | IntegerField | Neçə pulsuz vakansiya yerləşdirib (default 0) |
| `paid_jobs_balance` | IntegerField | Neçə pullu vakansiya hüququ var (default 0) |
| `USERNAME_FIELD` | | `email` — login email ilə |
| `groups` | M2M | AbstractUser-dan |
| `user_permissions` | M2M | AbstractUser-dan |

**Serializers:**
- **`RegisterSerializer`** — Qeydiyyat. `password` write-only, min 8 simvol. `create()` metodu `create_user()` çağırır.
- **`UserSerializer`** — Profil oxuma/yeniləmə. `id` və `email` read-only.

**View-lər:**
- **`RegisterView(CreateAPIView)`** — AllowAny. POST request ilə yeni user yaradır.
- **`ProfileView(RetrieveUpdateAPIView)`** — IsAuthenticated. `get_object()` `request.user` qaytarır.

**URL-lər:**
| Endpoint | Metod | İcazə |
|---|---|---|
| `POST /api/auth/register/` | Register | AllowAny |
| `POST /api/auth/login/` | Token al | AllowAny |
| `POST /api/auth/refresh/` | Token yenilə | AllowAny |
| `GET/PUT /api/auth/profile/` | Profil | IsAuthenticated |

**JWT Axışı:**
1. Login → `{access_token, refresh_token}` alınır
2. Hər sorğuda header: `Authorization: Bearer <access_token>`
3. Access token bitəndə refresh token ilə yenisi alınır
4. Token blacklist — logout zamanı token bloklanır

---

### 3.2 `jobs` — Vakansiyalar

**4 Models:**

#### `Category` — Kateqoriya
| Field | Tip |
|---|---|
| `name` | CharField(100) |
| `slug` | SlugField, unique |
| `color` | CharField(100) — Tailwind gradient class |
| `icon` | CharField(50) — Lucide icon adı |
| `image` | ImageField — SVG ikon |
| `order` | IntegerField |

**Xüsusiyyətlər:** `save()` avtomatik slug yaradır. `ordering = ["order"]`.

#### `Job` — Vakansiya (əsas model)
| Field | Tip | Qeyd |
|---|---|---|
| `title` | CharField(255) | Vəzifə adı |
| `slug` | SlugField | unique, avtomatik yaranır |
| `company` | FK → `Company` | CASCADE, `related_name="jobs"` |
| `category` | FK → `Category` | SET_NULL, nullable |
| `location` | CharField(100) | Şəhər/ünvan |
| `salary_min` | DecimalField | nullable |
| `salary_max` | DecimalField | nullable |
| `salary_text` | CharField | Mətn formatında maaş |
| `type` | CharField(20) | `full-time`, `part-time`, `remote`, `freelance` |
| `experience` | CharField(100) | Təcrübə illəri |
| `description` | TextField | HTML dəstəyi ilə təsvir |
| `requirements` | JSONField | Tələblər siyahısı |
| `about_company` | TextField | Şirkət haqqında |
| `is_premium` | Boolean | Premium vakansiya |
| `is_high_salary` | Boolean | Yüksək maaş |
| `is_volunteer` | Boolean | Könüllü |
| `views_count` | Integer | Baxış sayı |
| `created_by` | FK → `CustomUser` | Kim yaradıb |
| `likes` | M2M → `CustomUser` | Bəyənənlər |
| `is_active` | Boolean | Aktiv/Deaktiv |
| `created_at` | DateTime | auto_now_add |
| `updated_at` | DateTime | auto_now |

#### `JobApplication` — Müraciət
| Field | Tip |
|---|---|
| `job` | FK → `Job` (CASCADE) |
| `applicant` | FK → `CustomUser` (CASCADE) |
| `cover_letter` | TextField |
| `cv_file` | FileField |
| `status` | pending/reviewed/rejected/accepted |
| `applied_at` | DateTime |

**Constraint:** `unique_together = ["job", "applicant"]` — bir işə bir dəfə müraciət.

#### `SavedJob` — Saxlanılan vakansiyalar
| Field | Tip |
|---|---|
| `user` | FK → `CustomUser` |
| `job` | FK → `Job` |
| `saved_at` | DateTime |

**Constraint:** `unique_together = ["user", "job"]`.

**Serializers:**
- **`CategorySerializer`** — Bütün field-lər
- **`JobListSerializer`** — List üçün yüngül serializer. `company_name`, `company_slug`, `category_name` source ilə. `likes_count` SerializerMethodField.
- **`JobDetailSerializer`** — Tam məlumat. `is_liked` cari istifadəçinin bəyənmə statusu.
- **`JobCreateSerializer`** — Yaratma üçün. `created_by` avtomatik əlavə olunur.
- **`JobApplicationSerializer`** — Müraciət. `applicant` read-only.
- **`SavedJobSerializer`** — `job_detail` nested serializer ilə.

**View-lər:**

`CategoryViewSet(ReadOnlyModelViewSet)`:
- AllowAny
- Bütün kateqoriyaları qaytarır

`JobViewSet(ModelViewSet)` — **Ən mürəkkəb view**:
- Queryset: `select_related("company", "category").filter(is_active=True)`
- lookup_field: `slug` (ID yox, slug ilə axtarış)
- Filter: category__slug, type, location, is_premium, is_volunteer, is_high_salary
- Search: title, company__name, description
- Ordering: created_at, title, salary_min
- **Permissions**: create/update/destroy → IsAuthenticated, list/retrieve → AllowAny

**Custom Actions:**
| Action | Method | URL | Nə edir |
|---|---|---|---|
| `like` | POST | `/api/posts/{slug}/like/` | Like toggle |
| `save` | POST | `/api/posts/{slug}/save/` | Save toggle |
| `apply` | POST | `/api/posts/{slug}/apply/` | Müraciət göndər |
| `stats` | GET | `/api/posts/stats/` | Ümumi statistika |

**Free Jobs Limit Sistemi:**
- `settings.FREE_JOBS_LIMIT = 5` (default)
- Hər user 5 pulsuz vakansiya yerləşdirə bilər
- `create()` override: `user.free_jobs_used >= (5 + user.paid_jobs_balance)` → 403
- `perform_create()`: user-ın `free_jobs_used` +1 artır
- Tarif planı alanda `paid_jobs_balance` artır

**View Count:** `retrieve()` override: hər dəfə baxışda `views_count += 1`.

`JobApplicationViewSet(ModelViewSet)`:
- Employer öz vakansiyalarına gələn müraciətləri görür
- Jobseeker öz müraciətlərini görür

`SavedJobViewSet(ReadOnlyModelViewSet)`:
- Cari user-in saxladığı vakansiyalar

**Management Commands:**
- `seed_jobs.py` — 6 şirkət + 16 sample vakansiya yaradır
- `seed_category_icons.py` — 8 kateqoriya üçün SVG ikonlar yaradır

---

### 3.3 `companies` — Şirkətlər

**Model: `Company`**

| Field | Tip |
|---|---|
| `name` | CharField(255) |
| `slug` | SlugField, unique, avtomatik |
| `industry` | Sektor |
| `city` | Şəhər |
| `logo` | ImageField |
| `website` | URLField |
| `description` | TextField |
| `founded_year` | IntegerField, nullable |
| `employee_count` | İşçi sayı |
| `is_verified` | Təsdiqlənmiş status |
| `created_by` | FK → CustomUser |
| `created_at` | DateTime |

**Xüsusiyyətlər:** `save()` unikal slug yaradır.

**Permission: `IsOwnerOrReadOnly`:**
- SAFE_METHODS (GET) → hamı üçün
- Dəyişiklik → yalnız `created_by` olan user

**View: `CompanyViewSet(ModelViewSet)`**
- lookup_field: `slug`
- Search: name, industry, city
- Ordering: name, created_at

---

### 3.4 `jobseekers` — İşaxtaran Profilləri

**Model: `JobSeekerProfile`**

| Field | Tip |
|---|---|
| `user` | O2O → `CustomUser` |
| `profession` | Peşə |
| `city` | Şəhər |
| `age` | Integer, nullable |
| `gender` | male/female |
| `skills` | JSONField (bacarıqlar siyahısı) |
| `photo` | ImageField |
| `experience` | Təcrübə |
| `education` | Təhsil |
| `languages` | JSONField (dillər siyahısı) |
| `cv_file` | FileField |
| `is_visible` | Boolean (profil gizlətmə) |

**View: `JobSeekerViewSet(ModelViewSet)`**
- List: yalnız `is_visible=True` olanlar
- Retrieve: əgər öz profilinə baxırsa, gizli olsa da göstərir
- Filter: city, gender
- Search: profession, user email/name

---

### 3.5 `blog` — Bloq

**2 Models:**

`BlogCategory` — Bloq kateqoriyası (name, slug)

`BlogArticle` — Məqalə
| Field | Tip |
|---|---|
| `title` | CharField(255) |
| `slug` | SlugField, unique |
| `content` | TextField |
| `excerpt` | Qısa məzmun |
| `category` | FK → `BlogCategory` |
| `author` | FK → `CustomUser` |
| `cover_image` | ImageField |
| `is_published` | Boolean |
| `published_at` | DateTime |
| `created_at` | DateTime |
| `updated_at` | DateTime |

**View-lər:**
- `BlogCategoryViewSet` — ReadOnly, AllowAny
- `BlogArticleViewSet` — List: yalnız published. Create/update/destroy → IsAdminUser

---

### 3.6 `professions` — Peşələr

**Model: `Profession`** — sadəcə `name` və `slug`.

**View:** `ProfessionViewSet(ModelViewSet)`
- Search: name
- List/retrieve: AllowAny
- Create/update/destroy: IsAdminUser

---

### 3.7 `contact` — Əlaqə

**Model: `ContactMessage`**
| Field | Tip |
|---|---|
| `name` | CharField |
| `email` | EmailField |
| `subject` | CharField |
| `message` | TextField |
| `is_read` | Boolean (admin üçün) |

**View:** `ContactCreateView(CreateAPIView)` — AllowAny, heç bir auth tələb olunmur.

---

### 3.8 `pricing` — Tarif Planları

**2 Models:**

`PricingPlan` — Tarif planı
| Field | Tip | Qeyd |
|---|---|---|
| `plan_id` | CharField(20) | `starter`, `professional`, `business`, `enterprise` |
| `name` | CharField(100) | |
| `price` | DecimalField | nullable (enterprise custom) |
| `vacancy_count` | CharField(50) | "1", "5", "25", "unlimited" |
| `premium_days` | Integer | Neçə gün premium |
| `is_featured` | Boolean | Önə çıxarılan |
| `has_statistics` | Boolean | Statistikalar |
| `has_support` | Boolean | Dəstək |
| `is_popular` | Boolean | Populyar etiketi |

`Order` — Sifariş
| Field | Tip |
|---|---|
| `user` | FK → CustomUser |
| `plan` | FK → PricingPlan |
| `amount` | Decimal |
| `status` | pending/paid/cancelled/completed |
| `paid_at` | DateTime, nullable |

**View-lər:**
- `PricingPlanViewSet` — ReadOnly, AllowAny, yalnız `is_active=True`
- `OrderCreateView` — IsAuthenticated. `perform_create` user-i əlavə edir
- `OrderListView` — IsAuthenticated. Cari user-in sifarişləri

**Axış:**
1. User tarif planlarını görür
2. Plan seçib sifariş yaradır → status `pending`
3. Admin sifarişi təsdiqləyəndə → status `paid`, `paid_jobs_balance` artır

---

### 3.9 `headhunting` — Headhunting

**Model: `HeadhuntingRequest`**
- Şirkət məlumatları, əlaqə şəxsi, tələblər
- `plan_type`: standard/premium/enterprise
- `status`: pending/in_progress/completed/rejected

**View:** `HeadhuntingRequestCreateView(CreateAPIView)` — AllowAny. Əgər user autentifikasiya olunubsa, `created_by` əlavə olunur.

---

### 3.10 `stats` — Statistikalar

**View: `StatsView(APIView)`** — AllowAny. GET sorğusuna cavab:

```json
{
  "total_jobs": 20,
  "active_jobs": 20,
  "total_companies": 7,
  "total_users": 6,
  "total_jobseekers": 2,
  "total_employers": 3
}
```

---

## 4. API URL Xəritəsi

| Endpoint | Auth | Metod | Nə edir |
|---|---|---|---|
| `POST /api/auth/register/` | - | POST | Qeydiyyat |
| `POST /api/auth/login/` | - | POST | Giriş (token al) |
| `POST /api/auth/refresh/` | - | POST | Token yenilə |
| `GET/PUT /api/auth/profile/` | Bearer | GET/PUT | Profil |
| `GET /api/categories/` | - | GET | Kateqoriyalar |
| `GET /api/posts/` | - | GET | Vakansiyalar (səhifələnmiş) |
| `GET /api/posts/{slug}/` | - | GET | Vakansiya detal |
| `POST /api/posts/` | Bearer | POST | Vakansiya yarat |
| `POST /api/posts/{slug}/like/` | Bearer | POST | Like/Unlike |
| `POST /api/posts/{slug}/save/` | Bearer | POST | Saxla/Çıxar |
| `POST /api/posts/{slug}/apply/` | Bearer | POST | Müraciət et |
| `GET /api/posts/stats/` | - | GET | Statistikalar |
| `GET /api/companies/` | - | GET | Şirkətlər |
| `GET /api/companies/{slug}/` | - | GET | Şirkət detal |
| `POST /api/companies/` | Bearer | POST | Şirkət yarat |
| `GET /api/jobseekers/` | - | GET | İşaxtaranlar |
| `GET /api/blog/articles/` | - | GET | Bloq məqalələri |
| `GET /api/blog/articles/{slug}/` | - | GET | Məqalə detal |
| `GET /api/professions/` | - | GET | Peşələr |
| `POST /api/contact/` | - | POST | Əlaqə mesajı |
| `GET /api/pricing/plans/` | - | GET | Tarif planları |
| `POST /api/pricing/orders/` | Bearer | POST | Sifariş yarat |
| `GET /api/pricing/orders/list/` | Bearer | GET | Sifarişlərim |
| `POST /api/headhunting/requests/` | - | POST | Headhunting |
| `GET /api/stats/` | - | GET | Statistikalar |
| `GET /api/docs/` | - | GET | Swagger UI |
| `GET /api/redoc/` | - | GET | Redoc |
| `GET /api/schema/` | - | GET | OpenAPI schema |

---

## 5. Permission Sistemi

| Səviyyə | Harada istifadə olunur |
|---|---|
| `AllowAny` | Kateqoriyalar, vakansiya list/detal, şirkət list/detal, blog, peşələr, əlaqə, pricing planlar, stats, headhunting |
| `IsAuthenticated` | Profil, vakansiya yarat/düzəlt/sil, like/save/apply, şirkət yarat, jobseeker profil, sifarişlər |
| `IsAdminUser` | Bloq məqaləsi yarat/düzəlt/sil, peşə yarat/düzəlt/sil |
| `IsOwnerOrReadOnly` | Şirkət (custom permission — yalnız yaradan düzəldə bilər) |

---

## 6. Əsas Business Logic

### Vacancy Free Limit
- Hər user 5 pulsuz vakansiya yerləşdirə bilər
- Limit dolanda 403 qayıdır: "Pulsuz vakansiya limitiniz bitdi"
- Limit artırmaq üçün tarif planı alınmalıdır
- Plan alınanda `paid_jobs_balance` artır

### View Count
- Hər detal baxışda `views_count += 1`

### Like/Unlike Toggle
- Əgər artıq like edibsə → unlike
- Like deyilsə → like

### Save/Unsave Toggle
- Əgər artıq saxlayıbsa → sil
- Saxlamayıbsa → əlavə et

### Job Application Uniqueness
- Eyni user eyni işə bir dəfə müraciət edə bilər (`unique_together`)

---

## 7. İstifadə Olunan Texnologiyalar

| Texnologiya | Məqsəd |
|---|---|
| Django 5.x | Backend framework |
| Django REST Framework | API yaratma |
| SimpleJWT | JWT autentifikasiya |
| drf-spectacular | Swagger/Redoc dokumentasiya |
| django-filter | Filter, search, ordering |
| django-cors-headers | CORS |
| django-cleanup | Media faylları avtomatik təmizləmə |
| SQLite3 | Database (development) |
| Pillow | Şəkil emalı |

---

## 8. Mühüm Qeydlər

- **Frontend** Next.js ilə yazılıb, port 3000-də işləyir
- **Backend** port 8000-də işləyir
- **Admin panel**: `/admin/` — `admin@busy.az` / `admin123`
- **Kateqoriyalar**: IT, Marketing, Sales, HR, Design, Finance, Education, Healthcare (hərəyə aid SVG ikon)
- **Şirkətlər**: TechHub, AzInTelecom, Marketing Pro, Finans İnstitutu, MediGroup, Təhsil Mərkəzi
- **Vakansiyalar**: 20 ədəd (hər kateqoriyada ən az 2)
- **Media faylları**: Kateqoriya SVQ-ləri, şirkət loqoları, CV-lər
- **Sifariş sistemi**: Hal-hazırda ödəniş gateway-i yoxdur, admin manual təsdiq edir
