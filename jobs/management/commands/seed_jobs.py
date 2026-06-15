import os
from django.core.management.base import BaseCommand
from django.utils.text import slugify
from accounts.models import CustomUser
from companies.models import Company
from jobs.models import Category, Job


class Command(BaseCommand):
    help = "Creates 2-3 sample job listings per category"

    def handle(self, *args, **options):
        admin = CustomUser.objects.filter(is_superuser=True).first()
        if not admin:
            admin = CustomUser.objects.first()
        if not admin:
            self.stdout.write(self.style.ERROR("No user found"))
            return

        companies_data = [
            {"name": "TechHub", "industry": "IT", "city": "Baku", "employee_count": "50-200", "is_verified": True},
            {"name": "AzInTelecom", "industry": "IT / Telekommunikasiya", "city": "Baku", "employee_count": "200-500", "is_verified": True},
            {"name": "Marketing Pro", "industry": "Marketing", "city": "Baku", "employee_count": "10-50", "is_verified": True},
            {"name": "Finans İnstitutu", "industry": "Maliyyə", "city": "Baku", "employee_count": "100-300", "is_verified": True},
            {"name": "MediGroup", "industry": "Səhiyyə", "city": "Baku", "employee_count": "50-200", "is_verified": False},
            {"name": "Təhsil Mərkəzi", "industry": "Təhsil", "city": "Gəncə", "employee_count": "10-50", "is_verified": True},
        ]

        companies = {}
        for cd in companies_data:
            name = cd["name"]
            existing = Company.objects.filter(name=name).first()
            if existing:
                companies[name] = existing
                continue
            company = Company.objects.create(
                name=name,
                industry=cd["industry"],
                city=cd["city"],
                employee_count=cd["employee_count"],
                is_verified=cd["is_verified"],
                created_by=admin,
            )
            companies[name] = company
            self.stdout.write(f"  Company created: {name}")

        if not companies:
            self.stdout.write(self.style.ERROR("No companies available"))
            return

        jobs_data = [
            # IT (2)
            {"title": "Senior Python Developer", "company": "TechHub", "category": "it", "location": "Baku", "type": Job.JobType.FULL_TIME, "salary_min": 3000, "salary_max": 5000, "experience": "3-5 il", "description": "Python backend developer üçün vakansiya. Django, DRF, PostgreSQL bilikləri tələb olunur."},
            {"title": "Frontend Developer (React)", "company": "AzInTelecom", "category": "it", "location": "Baku", "type": Job.JobType.FULL_TIME, "salary_min": 2500, "salary_max": 4000, "experience": "2-4 il", "description": "React, Next.js, TypeScript ilə işləyə biləcək frontend developer axtarılır."},
            {"title": "DevOps Engineer", "company": "TechHub", "category": "it", "location": "Baku", "type": Job.JobType.REMOTE, "salary_min": 3500, "salary_max": 5500, "experience": "3-6 il", "description": "Docker, Kubernetes, CI/CD pipeline qurmaq üçün DevOps mühəndisi axtarılır."},

            # Marketing (2)
            {"title": "Rəqəmsal Marketinq Mütəxəssisi", "company": "Marketing Pro", "category": "marketing", "location": "Baku", "type": Job.JobType.FULL_TIME, "salary_min": 1500, "salary_max": 2500, "experience": "1-3 il", "description": "SEO, SEM, sosial media menecment üzrə təcrübəli mütəxəssis axtarılır."},
            {"title": "SMM Menecer", "company": "Marketing Pro", "category": "marketing", "location": "Baku", "type": Job.JobType.FULL_TIME, "salary_min": 1200, "salary_max": 2000, "experience": "1-2 il", "description": "Instagram, Facebook, LinkedIn platformalarında idarəetmə təcrübəsi olan SMM menecer axtarılır."},

            # Sales (2)
            {"title": "Satış Meneceri", "company": "AzInTelecom", "category": "sales", "location": "Baku", "type": Job.JobType.FULL_TIME, "salary_min": 1000, "salary_max": 3000, "experience": "2-5 il", "description": "B2B satış təcrübəsi olan satış meneceri axtarılır. Komissiya sistemi mövcuddur."},
            {"title": "Satış Təmsilçisi", "company": "TechHub", "category": "sales", "location": "Baku", "type": Job.JobType.FULL_TIME, "salary_min": 800, "salary_max": 1500, "experience": "0-1 il", "description": "IT məhsullarının satışı üzrə gənc və dinamik təmsilçi axtarılır."},

            # HR (2)
            {"title": "HR Mütəxəssisi", "company": "Finans İnstitutu", "category": "hr", "location": "Baku", "type": Job.JobType.FULL_TIME, "salary_min": 1200, "salary_max": 1800, "experience": "2-4 il", "description": "İşə qəbul, adaptasiya və performans idarəetməsi üzrə HR mütəxəssisi axtarılır."},
            {"title": "Təlim və İnkişaf Mütəxəssisi", "company": "Təhsil Mərkəzi", "category": "hr", "location": "Gəncə", "type": Job.JobType.FULL_TIME, "salary_min": 1000, "salary_max": 1500, "experience": "1-3 il", "description": "Korporativ təlimlərin təşkili və işçilərin inkişafı üzrə mütəxəssis axtarılır."},

            # Design (2)
            {"title": "UI/UX Dizayner", "company": "TechHub", "category": "design", "location": "Baku", "type": Job.JobType.FULL_TIME, "salary_min": 2000, "salary_max": 3500, "experience": "2-4 il", "description": "Figma, Adobe XD, user research təcrübəsi olan UI/UX dizayner axtarılır."},
            {"title": "Qrafik Dizayner", "company": "Marketing Pro", "category": "design", "location": "Baku", "type": Job.JobType.FREELANCE, "salary_min": 800, "salary_max": 1200, "experience": "1-3 il", "description": "Adobe Photoshop, Illustrator, CorelDRAW bilikləri olan qrafik dizayner axtarılır."},

            # Finance (2)
            {"title": "Mühasib", "company": "Finans İnstitutu", "category": "finance", "location": "Baku", "type": Job.JobType.FULL_TIME, "salary_min": 1200, "salary_max": 2000, "experience": "2-5 il", "description": "1C proqramı ilə iş təcrübəsi olan baş mühasib axtarılır."},
            {"title": "Maliyyə Analitiki", "company": "Finans İnstitutu", "category": "finance", "location": "Baku", "type": Job.JobType.FULL_TIME, "salary_min": 2000, "salary_max": 3500, "experience": "3-5 il", "description": "Maliyyə hesabatları, büdcə planlaması və risk analizi üzrə analitik axtarılır."},

            # Education (2)
            {"title": "İngilis dili Müəllimi", "company": "Təhsil Mərkəzi", "category": "education", "location": "Gəncə", "type": Job.JobType.PART_TIME, "salary_min": 600, "salary_max": 1000, "experience": "1-3 il", "description": "IELTS/TOEFL sertifikatı olan ingilis dili müəllimi axtarılır."},
            {"title": "Riyaziyyat Müəllimi", "company": "Təhsil Mərkəzi", "category": "education", "location": "Gəncə", "type": Job.JobType.PART_TIME, "salary_min": 500, "salary_max": 900, "experience": "1-4 il", "description": "Ali riyaziyyat və məktəb riyaziyyatı üzrə müəllim axtarılır."},

            # Healthcare (2)
            {"title": "Həkim (Terapevt)", "company": "MediGroup", "category": "healthcare", "location": "Baku", "type": Job.JobType.FULL_TIME, "salary_min": 2000, "salary_max": 4000, "experience": "3-10 il", "description": "5 illik iş təcrübəsi olan terapevt həkim axtarılır."},
            {"title": "Tibb Bacısı", "company": "MediGroup", "category": "healthcare", "location": "Baku", "type": Job.JobType.FULL_TIME, "salary_min": 800, "salary_max": 1200, "experience": "1-3 il", "description": "Təcrübəli tibb bacısı axtarılır. Növbəli iş qrafiki."},
        ]

        created_count = 0
        for jd in jobs_data:
            company_obj = companies.get(jd["company"])
            category_obj = Category.objects.filter(slug=jd["category"]).first()
            if not company_obj or not category_obj:
                continue

            slug = slugify(jd["title"])
            counter = 1
            while Job.objects.filter(slug=slug).exists():
                slug = f"{slugify(jd['title'])}-{counter}"
                counter += 1

            Job.objects.create(
                title=jd["title"],
                slug=slug,
                company=company_obj,
                category=category_obj,
                location=jd["location"],
                salary_min=jd.get("salary_min"),
                salary_max=jd.get("salary_max"),
                type=jd["type"],
                experience=jd.get("experience", ""),
                description=jd["description"],
                requirements=[],
                is_premium=False,
                is_high_salary=False,
                is_volunteer=False,
                is_active=True,
                created_by=admin,
            )
            created_count += 1

        total = Job.objects.count()
        self.stdout.write(self.style.SUCCESS(f"Created {created_count} new jobs. Total jobs: {total}"))
