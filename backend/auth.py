import os, random, time, datetime
from typing import Optional
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, EmailStr
from jose import jwt
import resend
from dotenv import load_dotenv
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from psycopg2 import extras

# Local imports
from database import get_db_conn, User

security = HTTPBearer(auto_error=False)

load_dotenv()

router = APIRouter(prefix="/auth", tags=["auth"])

# Configuration
RESEND_API_KEY = os.getenv("RESEND_API_KEY", "")
JWT_SECRET = os.getenv("JWT_SECRET", "change-me-in-production")
JWT_ALGORITHM = "HS256"

if RESEND_API_KEY:
    resend.api_key = RESEND_API_KEY

# In-memory stores (Use Redis or DB in production)
otp_store = {} # {email: {"otp": "123456", "expires": timestamp}}

class EmailRequest(BaseModel):
    email: EmailStr
    mode: Optional[str] = "login" # "login" or "register"

class VerifyRequest(BaseModel):
    email: EmailStr
    otp: str

class PasswordSetupRequest(BaseModel):
    email: str
    password: str

def generate_otp():
    return "".join([str(random.randint(0, 9)) for _ in range(6)])

@router.post("/next-step")
async def get_next_step(request: EmailRequest, conn=Depends(get_db_conn)):
    email = request.email.lower()
    
    with conn.cursor(cursor_factory=extras.RealDictCursor) as cur:
        cur.execute("SELECT * FROM users WHERE email = %s", (email,))
        user_data = cur.fetchone()
    
    if request.mode == "register":
        if user_data:
            raise HTTPException(status_code=400, detail="Bu e-posta adresi zaten kayıtlı. Lütfen giriş yapın.")
        return {"next_step": "otp", "message": "Kayıt için doğrulama kodu gönderilecek."}
    
    if request.mode == "forgot_password":
        if not user_data:
            raise HTTPException(status_code=404, detail="Bu e-posta adresiyle kayıtlı bir hesap bulunamadı.")
        return {"next_step": "otp", "message": "Şifre sıfırlama için doğrulama kodu gönderilecek."}

    # Default: Login mode
    if not user_data:
        raise HTTPException(status_code=404, detail="Bu e-posta adresiyle kayıtlı bir hesap bulunamadı.")
    
    if user_data.get('hashed_password'):
        return {"next_step": "password", "message": "Lütfen şifrenizi girin."}
    else:
        return {"next_step": "otp", "message": "E-posta adresinize giriş kodu gönderilecek."}

@router.post("/login")
async def login_with_password(request: PasswordSetupRequest, conn=Depends(get_db_conn)):
    email = request.email.lower()
    
    with conn.cursor(cursor_factory=extras.RealDictCursor) as cur:
        cur.execute("SELECT * FROM users WHERE email = %s", (email,))
        user_data = cur.fetchone()
    
    if not user_data or not user_data.get('hashed_password'):
        raise HTTPException(status_code=400, detail="Kullanıcı bulunamadı veya şifre belirlenmemiş.")
    
    if not verify_password(request.password, user_data['hashed_password']):
        raise HTTPException(status_code=401, detail="Geçersiz şifre.")
    
    token_data = {
        "sub": email, 
        "id": user_data['id'],
        "exp": int(time.time()) + 86400 * 7  # float → int
    }
    token = jwt.encode(token_data, JWT_SECRET, algorithm=JWT_ALGORITHM)
    
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "id": user_data['id'],
            "email": user_data['email'],
            "credits": user_data['credits']
        }
    }

@router.post("/send-otp")
async def send_otp(request: EmailRequest, conn=Depends(get_db_conn)):
    email = request.email.lower()
    
    # In-memory rate limit — yeni kullanıcıları da kapsar
    if email in otp_store:
        elapsed = time.time() - otp_store[email].get("sent_at", 0)
        if elapsed < 60:
            raise HTTPException(status_code=429, detail=f"Lütfen {int(60 - elapsed)} saniye sonra tekrar deneyin.")
    
    # DB rate limit — mevcut kullanıcılar için
    with conn.cursor(cursor_factory=extras.RealDictCursor) as cur:
        cur.execute("SELECT * FROM users WHERE email = %s", (email,))
        user_data = cur.fetchone()
        
        if user_data and user_data.get('last_otp_sent'):
            elapsed = (datetime.datetime.now(datetime.timezone.utc) - user_data['last_otp_sent']).total_seconds()
            if elapsed < 60:
                raise HTTPException(status_code=429, detail=f"Lütfen {int(60 - elapsed)} saniye sonra tekrar deneyin.")
    
    otp = generate_otp()
    otp_store[email] = {
        "otp": otp,
        "expires": time.time() + 600,
        "sent_at": time.time()  # rate limit için
    }
    
    if user_data:
        with conn.cursor() as cur:
            cur.execute("UPDATE users SET last_otp_sent = %s WHERE id = %s", 
                        (datetime.datetime.now(datetime.timezone.utc), user_data['id']))
            conn.commit()

    print(f"DEBUG: OTP for {email} is {otp}")
    
    if not RESEND_API_KEY or RESEND_API_KEY == "re_your_api_key":
        return {"message": "OTP generated (DEBUG MODE - check backend console)", "debug_otp": otp}
    
    try:
        params = {
            "from": "DataScienceTutor <mkemal@datasciencetutor.cloud>",
            "to": [email],
            "subject": f"DataScienceTutor Giriş Kodunuz: {otp}",
            "html": f"""
                <div style="font-family: sans-serif; padding: 20px; border: 1px solid #eee; border-radius: 10px; max-width: 400px; margin: auto;">
                    <h2 style="color: #333;">DataScienceTutor Giriş</h2>
                    <p>Platforma giriş yapmak için aşağıdaki 6 haneli kodu kullanın:</p>
                    <div style="background: #f4f4f4; padding: 15px; text-align: center; font-size: 24px; font-weight: bold; letter-spacing: 5px; color: #6366f1; border-radius: 5px;">
                        {otp}
                    </div>
                    <p style="font-size: 12px; color: #666; margin-top: 20px;">Bu kod 10 dakika süreyle geçerlidir.</p>
                </div>
            """
        }
        resend.Emails.send(params)
        return {"message": "Doğrulama kodu e-posta adresinize gönderildi."}
    except Exception as e:
        print(f"ERROR: Failed to send email: {e}")
        return {
            "message": "E-posta gönderilemedi (Domain doğrulanmamış olabilir).",
            "debug_otp": otp, 
            "is_debug": True
        }
import hashlib, secrets

def get_password_hash(password):
    salt = secrets.token_hex(16)
    phash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
    return f"{salt}${phash.hex()}"

def verify_password(plain_password, hashed_password):
    if not hashed_password or "$" not in hashed_password:
        return False
    salt, phash = hashed_password.split("$")
    new_phash = hashlib.pbkdf2_hmac('sha256', plain_password.encode(), salt.encode(), 100000)
    return new_phash.hex() == phash


@router.post("/set-password")
async def set_password(request: PasswordSetupRequest, conn=Depends(get_db_conn)):
    with conn.cursor(cursor_factory=extras.RealDictCursor) as cur:
        cur.execute("UPDATE users SET hashed_password = %s WHERE email = %s RETURNING id", 
                    (get_password_hash(request.password), request.email.lower()))
        updated = cur.fetchone()
        conn.commit()
    
    if not updated:
        raise HTTPException(status_code=404, detail="Kullanıcı bulunamadı.")
    
    return {"status": "success", "message": "Şifre başarıyla oluşturuldu."}

@router.post("/verify-otp")
async def verify_otp(request: VerifyRequest, conn=Depends(get_db_conn)):
    email = request.email.lower()
    if email not in otp_store:
        raise HTTPException(status_code=400, detail="Önce kod talep etmelisiniz.")
    
    stored = otp_store[email]
    if time.time() > stored["expires"]:
        del otp_store[email]
        raise HTTPException(status_code=400, detail="Kodun süresi dolmuş.")
    
    if str(stored["otp"]).strip() != str(request.otp).strip():
        raise HTTPException(status_code=400, detail="Geçersiz kod.")
    
    try:
        with conn.cursor(cursor_factory=extras.RealDictCursor) as cur:
            cur.execute("SELECT * FROM users WHERE email = %s", (email,))
            user_data = cur.fetchone()
            
            if not user_data:
                cur.execute("INSERT INTO users (email) VALUES (%s) RETURNING *", (email,))
                user_data = cur.fetchone()
                
                current_month = datetime.datetime.now().strftime("%Y-%m")
                cur.execute("""
                    INSERT INTO global_stats (month, total_users, total_credits_consumed)
                    VALUES (%s, 1, 0)
                    ON CONFLICT (month) DO UPDATE 
                    SET total_users = global_stats.total_users + 1
                """, (current_month,))
                conn.commit()
        
        needs_password = (user_data.get('hashed_password') is None)
        
        token_data = {
            "sub": email, 
            "id": user_data['id'],
            "exp": int(time.time()) + 86400 * 7  # float → int
        }
        token = jwt.encode(token_data, JWT_SECRET, algorithm=JWT_ALGORITHM)
        
        del otp_store[email]
        
        return {
            "access_token": token,
            "token_type": "bearer",
            "needs_password": needs_password,
            "user": {
                "id": user_data['id'],
                "email": user_data['email'],
                "credits": user_data['credits']
            }
        }
    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=f"Veritabanı hatası: {str(e)}")

async def get_current_user_db(res: Optional[HTTPAuthorizationCredentials] = Depends(security), conn=Depends(get_db_conn)):
    if not res:
        return None
    return await verify_token(res.credentials, conn)

async def verify_token(token: str, conn):
    try:
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            return None
            
        with conn.cursor(cursor_factory=extras.RealDictCursor) as cur:
            cur.execute("SELECT * FROM users WHERE email = %s", (email,))
            user_data = cur.fetchone()
        
        return User(user_data) if user_data else None
    except Exception:
        return None

def check_and_reset_daily_limits(user: User, conn):
    if not user:
        return
    today_str = datetime.datetime.now().strftime("%Y-%m-%d")
    if user.last_limit_reset_date != today_str:
        with conn.cursor() as cur:
            cur.execute("""
                UPDATE users SET daily_interviews = 0, daily_ai_validations = 0, last_limit_reset_date = %s 
                WHERE id = %s
            """, (today_str, user.id))
            conn.commit()
            user.daily_interviews = 0
            user.daily_ai_validations = 0
            user.last_limit_reset_date = today_str
