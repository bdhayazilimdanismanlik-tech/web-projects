from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict, EmailStr
from typing import List, Optional
import uuid
from datetime import datetime, timezone

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# ============ MODELS ============

class ContactForm(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: EmailStr
    phone: Optional[str] = None
    company: Optional[str] = None
    message: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class ContactFormCreate(BaseModel):
    name: str
    email: EmailStr
    phone: Optional[str] = None
    company: Optional[str] = None
    message: str

class CareerApplication(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: EmailStr
    phone: str
    position: str
    experience: str
    education: str
    message: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class CareerApplicationCreate(BaseModel):
    name: str
    email: EmailStr
    phone: str
    position: str
    experience: str
    education: str
    message: Optional[str] = None

class BlogPost(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    slug: str
    excerpt: str
    content: str
    image_url: Optional[str] = None
    category: str
    author: str = "BDHA Danışmanlık"
    published: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class BlogPostCreate(BaseModel):
    title: str
    slug: str
    excerpt: str
    content: str
    image_url: Optional[str] = None
    category: str
    author: str = "BDHA Danışmanlık"
    published: bool = True

class Reference(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    company_name: str
    logo_url: Optional[str] = None
    testimonial: Optional[str] = None
    contact_person: Optional[str] = None
    position: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

# ============ ROUTES ============

@api_router.get("/")
async def root():
    return {"message": "BDHA Danışmanlık API"}

@api_router.get("/health")
async def health_check():
    """Health check endpoint for deployment readiness"""
    try:
        # Check MongoDB connection
        await db.command("ping")
        return {
            "status": "healthy",
            "database": "connected",
            "service": "BDHA Danışmanlık API"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(e)
        }

# Contact Form Routes
@api_router.post("/contact", response_model=ContactForm)
async def submit_contact_form(input: ContactFormCreate):
    contact_dict = input.model_dump()
    contact_obj = ContactForm(**contact_dict)
    doc = contact_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.contact_forms.insert_one(doc)
    return contact_obj

@api_router.get("/contact", response_model=List[ContactForm])
async def get_contact_forms(skip: int = 0, limit: int = 50):
    forms = await db.contact_forms.find({}, {"_id": 0}).skip(skip).limit(limit).to_list(limit)
    for form in forms:
        if isinstance(form['created_at'], str):
            form['created_at'] = datetime.fromisoformat(form['created_at'])
    return forms

# Career Application Routes
@api_router.post("/careers/apply", response_model=CareerApplication)
async def submit_career_application(input: CareerApplicationCreate):
    app_dict = input.model_dump()
    app_obj = CareerApplication(**app_dict)
    doc = app_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.career_applications.insert_one(doc)
    return app_obj

@api_router.get("/careers/applications", response_model=List[CareerApplication])
async def get_career_applications(skip: int = 0, limit: int = 50):
    apps = await db.career_applications.find({}, {"_id": 0}).skip(skip).limit(limit).to_list(limit)
    for app in apps:
        if isinstance(app['created_at'], str):
            app['created_at'] = datetime.fromisoformat(app['created_at'])
    return apps

# Blog Routes
@api_router.get("/blog", response_model=List[BlogPost])
async def get_blog_posts(skip: int = 0, limit: int = 20):
    posts = await db.blog_posts.find({"published": True}, {"_id": 0}).sort("created_at", -1).skip(skip).limit(limit).to_list(limit)
    for post in posts:
        if isinstance(post['created_at'], str):
            post['created_at'] = datetime.fromisoformat(post['created_at'])
    return posts

@api_router.get("/blog/{slug}", response_model=BlogPost)
async def get_blog_post(slug: str):
    post = await db.blog_posts.find_one({"slug": slug, "published": True}, {"_id": 0})
    if not post:
        raise HTTPException(status_code=404, detail="Blog post not found")
    if isinstance(post['created_at'], str):
        post['created_at'] = datetime.fromisoformat(post['created_at'])
    return post

@api_router.post("/blog", response_model=BlogPost)
async def create_blog_post(input: BlogPostCreate):
    existing = await db.blog_posts.find_one({"slug": input.slug}, {"_id": 0})
    if existing:
        raise HTTPException(status_code=400, detail="A post with this slug already exists")
    post_dict = input.model_dump()
    post_obj = BlogPost(**post_dict)
    doc = post_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.blog_posts.insert_one(doc)
    return post_obj

# References Routes
@api_router.get("/references", response_model=List[Reference])
async def get_references(skip: int = 0, limit: int = 20):
    refs = await db.references.find({}, {"_id": 0}).skip(skip).limit(limit).to_list(limit)
    for ref in refs:
        if isinstance(ref['created_at'], str):
            ref['created_at'] = datetime.fromisoformat(ref['created_at'])
    return refs

@api_router.post("/references", response_model=Reference)
async def create_reference(input: dict):
    ref_obj = Reference(**input)
    doc = ref_obj.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    await db.references.insert_one(doc)
    return ref_obj

# Seed data endpoint
@api_router.post("/seed")
async def seed_data():
    # Seed blog posts
    blog_count = await db.blog_posts.count_documents({})
    if blog_count == 0:
        sample_posts = [
            {
                "id": str(uuid.uuid4()),
                "title": "2024 İş Gücü Trendleri ve Personel Temini",
                "slug": "2024-is-gucu-trendleri",
                "excerpt": "2024 yılında iş gücü piyasasında yaşanan değişimler ve personel temini stratejileri hakkında bilmeniz gerekenler.",
                "content": """<p>İş dünyası sürekli değişim içindedir ve 2024 yılı da bu değişimlerin yoğun yaşandığı bir dönem olmuştur. Personel temini alanında yeni yaklaşımlar ve stratejiler ön plana çıkmaktadır.</p>
                <h3>Esnek Çalışma Modelleri</h3>
                <p>Hibrit ve uzaktan çalışma modelleri artık kalıcı hale gelmiştir. Şirketler, çalışanlarına daha fazla esneklik sunarak yetenekli personeli çekmekte avantaj sağlamaktadır.</p>
                <h3>Dijital Yetkinlikler</h3>
                <p>Tüm sektörlerde dijital yetkinliklere olan talep artmaktadır. Personel temini süreçlerinde bu becerilerin değerlendirilmesi kritik önem taşımaktadır.</p>""",
                "image_url": "https://images.pexels.com/photos/3184465/pexels-photo-3184465.jpeg",
                "category": "Sektör Haberleri",
                "author": "BDHA Danışmanlık",
                "published": True,
                "created_at": datetime.now(timezone.utc).isoformat()
            },
            {
                "id": str(uuid.uuid4()),
                "title": "İş Sağlığı ve Güvenliği: Temel İlkeler",
                "slug": "is-sagligi-guvenligi-temel-ilkeler",
                "excerpt": "İşyerinde güvenli bir çalışma ortamı oluşturmak için uyulması gereken temel İSG ilkeleri.",
                "content": """<p>İş Sağlığı ve Güvenliği (İSG), çalışanların sağlığını korumak ve iş kazalarını önlemek için hayati öneme sahiptir.</p>
                <h3>Risk Değerlendirmesi</h3>
                <p>Her işyerinde kapsamlı bir risk değerlendirmesi yapılmalı ve potansiyel tehlikeler belirlenerek önlemler alınmalıdır.</p>
                <h3>Eğitim ve Bilinçlendirme</h3>
                <p>Çalışanlara düzenli İSG eğitimleri verilmeli ve güvenlik kültürü oluşturulmalıdır.</p>""",
                "image_url": "https://images.pexels.com/photos/5846261/pexels-photo-5846261.jpeg",
                "category": "İSG",
                "author": "BDHA Danışmanlık",
                "published": True,
                "created_at": datetime.now(timezone.utc).isoformat()
            },
            {
                "id": str(uuid.uuid4()),
                "title": "Etkili Bordrolama Süreçleri",
                "slug": "etkili-bordrolama-surecleri",
                "excerpt": "Bordrolama işlemlerinde dikkat edilmesi gereken noktalar ve verimlilik artırma yöntemleri.",
                "content": """<p>Bordrolama, insan kaynakları yönetiminin en kritik süreçlerinden biridir. Doğru ve zamanında yapılan bordrolama, çalışan memnuniyetini artırır.</p>
                <h3>Yasal Uyumluluk</h3>
                <p>SGK bildirimleri, vergi kesintileri ve yasal düzenlemelere tam uyum sağlanmalıdır.</p>
                <h3>Otomasyon</h3>
                <p>Modern bordrolama yazılımları ile hata oranı minimize edilebilir ve süreçler hızlandırılabilir.</p>""",
                "image_url": "https://images.pexels.com/photos/5926382/pexels-photo-5926382.jpeg",
                "category": "İK Yönetimi",
                "author": "BDHA Danışmanlık",
                "published": True,
                "created_at": datetime.now(timezone.utc).isoformat()
            }
        ]
        await db.blog_posts.insert_many(sample_posts)
    
    # Seed references
    ref_count = await db.references.count_documents({})
    if ref_count == 0:
        sample_refs = [
            {"id": str(uuid.uuid4()), "company_name": "ABC Üretim A.Ş.", "testimonial": "BDHA ile çalışmaya başladığımızdan beri personel süreçlerimiz çok daha verimli hale geldi.", "contact_person": "Ahmet Yılmaz", "position": "İK Müdürü", "created_at": datetime.now(timezone.utc).isoformat()},
            {"id": str(uuid.uuid4()), "company_name": "XYZ Lojistik", "testimonial": "Profesyonel ekip ve hızlı çözümler. Kesinlikle tavsiye ediyoruz.", "contact_person": "Mehmet Kaya", "position": "Genel Müdür", "created_at": datetime.now(timezone.utc).isoformat()},
            {"id": str(uuid.uuid4()), "company_name": "Deniz Gıda", "testimonial": "Bordrolama hizmetleri sayesinde büyük bir yükten kurtulduk.", "contact_person": "Ayşe Demir", "position": "Finans Direktörü", "created_at": datetime.now(timezone.utc).isoformat()},
            {"id": str(uuid.uuid4()), "company_name": "Star Tekstil", "testimonial": "İSG danışmanlığı konusunda gerçekten uzmanlar.", "contact_person": "Fatma Öz", "position": "Fabrika Müdürü", "created_at": datetime.now(timezone.utc).isoformat()},
        ]
        await db.references.insert_many(sample_refs)
    
    return {"message": "Seed data created successfully"}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
