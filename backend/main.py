import os, re, uvicorn, uuid, subprocess, json, datetime, time
from datetime import timezone
from typing import Optional
from fastapi import FastAPI, HTTPException, Depends, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI
from dotenv import load_dotenv
load_dotenv()

from pydantic import BaseModel
from psycopg2 import extras

# Local imports
import auth
import database
import iyzipay
from tasks import TASKS
from database import get_db_conn, User
from auth import get_current_user_db, verify_token
import skill_graph.router as skill_graph_router
import interview_ai.router as interview_router
from interview_ai.service import InterviewService

app = FastAPI(title="DataScienceTutor API")

# Initialize database tables
database.init_db()

app.include_router(auth.router)
app.include_router(skill_graph_router.router)
# We will include interview_router below, but we'll put the WS route here 
# to ensure it's picked up by the main app instance directly.

@app.websocket("/interview/ws")
async def interview_websocket(websocket: WebSocket):
    print("DEBUG: Interview WS connection attempt")
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=4001)
        return

    # Get connection manually
    from database import get_db_conn
    conn_gen = get_db_conn()
    conn = next(conn_gen)
    
    try:
        user = await verify_token(token, conn)
        from auth import check_and_reset_daily_limits
        check_and_reset_daily_limits(user, conn)
        
        # Allow access if plan is 'master' OR if it's their first time (free trial)
        has_trial = (user.total_interviews or 0) < 1
        if not user or (user.subscription_plan != 'master' and not has_trial):
            print(f"DEBUG: User {user.email if user else 'None'} rejected. Plan: {user.subscription_plan if user else 'N/A'}, Interviews: {user.total_interviews}")
            await websocket.accept()
            await websocket.send_json({
                "type": "error",
                "data": f"Bu özellik Master paket kullanıcılarına özeldir. Ücretsiz deneme hakkınız dolmuş olabilir. (Mevcut Plan: {user.subscription_plan if user else 'Giriş Yapılmadı'})"
            })
            await websocket.close(code=4003)
            return

        limit = 15 if user.subscription_plan == 'master' else 1
        if user.daily_interviews >= limit:
            await websocket.accept()
            await websocket.send_json({
                "type": "error",
                "data": f"Adil kullanım kotasına (Günlük {limit} mülakat) ulaştınız. Lütfen yarın tekrar deneyin."
            })
            await websocket.close(code=4003)
            return

        with conn.cursor() as cur:
            cur.execute("UPDATE users SET daily_interviews = daily_interviews + 1, total_interviews = total_interviews + 1 WHERE id = %s", (user.id,))
            conn.commit()

        await websocket.accept()
        service = interview_router.get_interview_service()
        if not service:
            # Fallback if not initialized yet
            from interview_ai.service import InterviewService
            # We'll use a placeholder llm_client if needed, but it should be initialized
            service = interview_router._interview_service
        
        current_state = {
            "question": None,
            "question_count": 0,
            "code": "",
            "last_active": time.time(),
            "is_completed": False
        }

        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            action = message.get("action")
            print(f"WS ACTION: {action} from {user.email}")

            if action == "start":
                question_id = message.get("question_id")
                current_state["question_count"] = 1
                
                if question_id:
                    from interview_ai.library import INTERVIEW_LIBRARY
                    question = next((q for q in INTERVIEW_LIBRARY if q.id == question_id), None)
                    if not question:
                        question = service.get_random_question(step=1)
                else:
                    question = service.get_random_question(step=1)
                
                current_state["question"] = question
                starter_code = question.starter_code or ""
                if question.dataset_script:
                    starter_code = f"# Dataset Loading\n{question.dataset_script}\n\n{starter_code}"

                await websocket.send_json({
                    "type": "question",
                    "data": {
                        "id": question.id,
                        "count": 1,
                        "text": f"Geliştirme Görevi [1/4]: {question.question_text}",
                        "starter_code": starter_code,
                        "dataset_info": "Dataset automatically loaded into variables X, y or data." if question.dataset_script else None
                    }
                })

            elif action == "code_update":
                current_state["code"] = message.get("code", "")
                current_state["last_active"] = time.time()
                error = service.check_syntax(current_state["code"])
                await websocket.send_json({
                    "type": "lint",
                    "data": {"error": error}
                })

            elif action == "idle_check":
                print(f"DEBUG: Processing idle_check for {user.email}")
                if current_state["question"] and not current_state["is_completed"]:
                    passed = True
                    if current_state["question"].test_script:
                        try:
                            result = service.run_pytest(current_state["code"], current_state["question"].test_script)
                            
                            # Robust Success Detection
                            exit_status = result.get("exitstatus", result.get("exit_code"))
                            
                            # Fallback: Check summary in JSON report
                            summary = result.get("summary", {})
                            total_tests = summary.get("total", 0)
                            passed_tests = summary.get("passed", 0)
                            failed_tests = summary.get("failed", 0)
                            
                            if total_tests > 0:
                                passed = (failed_tests == 0 and passed_tests > 0)
                            else:
                                passed = (exit_status == 0)
                            
                            print(f"DEBUG: result summary: {summary}, exit_status: {exit_status}, passed: {passed}")
                            await websocket.send_json({
                                "type": "test_result",
                                "data": {"passed": passed, "details": result}
                            })
                        except Exception as e:
                            print(f"DEBUG: run_pytest failed: {e}")
                            passed = False
                    
                    if passed:
                        await service.record_success(
                            user_id=user.id,
                            skill_id=current_state["question"].topic.lower().replace(" ", "-"),
                            challenge_id=f"{current_state['question'].id}-step-{current_state['question_count']}",
                            xp_earned=100
                        )

                        if current_state["question_count"] >= 4:
                            current_state["is_completed"] = True
                            await websocket.send_json({
                                "type": "completion",
                                "data": {
                                    "text": "Mükemmel! Kodunuzu 4 aşamada en üst seviyeye taşıdınız. Mülakat başarıyla tamamlandı.",
                                    "summary": "Mülakat Başarılı!"
                                }
                            })
                        else:
                            current_state["question_count"] += 1
                            # 1. Ask WHY (Reasoning)
                            why_question = await service.generate_conceptual_question(
                                current_state["question"].topic, 
                                current_state["code"]
                            )
                            await websocket.send_json({
                                "type": "ai_follow_up",
                                "data": {
                                    "text": f"✅ Testler Başarılı! Peki, {why_question}",
                                    "can_continue": False
                                }
                            })
                            # Lock editor until they answer reasoning
                            await websocket.send_json({"type": "lock_editor", "data": True})

                    else:
                        # Tests failed, send Pytest output DIRECTLY (Save AI credits)
                        await websocket.send_json({
                            "type": "info",
                            "data": "Kodunuz testlerden geçemedi. Lütfen terminal çıktısını inceleyin."
                        })

            elif action == "answer":
                user_answer = message.get("text", "")
                
                # 1. AI evaluates the reasoning
                feedback = await service.evaluate_answer(
                    current_state["question"].topic,
                    current_state["code"],
                    user_answer
                )
                
                # 2. AI gives NEXT task
                next_task = await service.generate_refinement_task(
                    current_state["question"].topic, 
                    current_state["code"],
                    current_state["question_count"]
                )
                
                await websocket.send_json({
                    "type": "ai_follow_up",
                    "data": {
                        "text": f"🤖 **Mentor Geri Bildirimi:** {feedback}\n\n---\n\n🚀 **Yeni Görev [{current_state['question_count']}/4]:**\n\n{next_task}",
                        "can_continue": False
                    }
                })
                # Unlock editor for next task
                await websocket.send_json({"type": "lock_editor", "data": False})

            elif action == "leave":
                await websocket.send_json({"type": "info", "data": "Odayı terk ettiniz."})
                break

    except WebSocketDisconnect:
        pass
    except Exception as e:
        print(f"WS Error: {e}")
    finally:
        try:
            next(conn_gen, None)
        except:
            pass

app.include_router(interview_router.router)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Iyzico Configuration ─────────────────────────────────────────────
IYZICO_CONFIG = {
    "api_key": os.getenv("IYZICO_API_KEY", "sandbox-your-api-key"),
    "secret_key": os.getenv("IYZICO_SECRET_KEY", "sandbox-your-secret-key"),
    "base_url": os.getenv("IYZICO_BASE_URL", "https://sandbox-api.iyzipay.com")
}

def get_iyzico_options():
    return {
        "api_key": IYZICO_CONFIG["api_key"],
        "secret_key": IYZICO_CONFIG["secret_key"],
        "base_url": IYZICO_CONFIG["base_url"]
    }

# ── LLM Configuration ────────────────────────────────────────────────
base_url = os.getenv("OPENAI_BASE_URL", "https://api.deepinfra.com/v1/openai")
api_key = os.getenv("DEEPINFRA_API_KEY") or os.getenv("OPENAI_API_KEY", "")
model_name = os.getenv("OPENAI_MODEL", "Qwen/Qwen3-235B-A22B-Instruct-2507")

class LLMClient:
    def __init__(self):
        print("INFO: Initializing Remote LLM Client")
        self.client = OpenAI(base_url=base_url, api_key=api_key)

    def chat_completion(self, messages: list[dict], temperature: float = 0.2) -> str:
        response = self.client.chat.completions.create(
            model=model_name,
            messages=messages,
            temperature=temperature
        )
        return response.choices[0].message.content

llm_client = LLMClient()

# Initialize Interview AI Service
interview_router._interview_service = InterviewService(llm_client, get_db_conn)

# ── Shared Directory for Pyodide ─────────────────────────────────────
SHARED_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "shared"))
os.makedirs(SHARED_ROOT, exist_ok=True)

def _get_user_dir(user_id: str = "guest"):
    user_dir = os.path.join(SHARED_ROOT, user_id)
    os.makedirs(user_dir, exist_ok=True)
    return user_dir

def write_shared_file(path: str, content: str, user_id: str = "guest"):
    user_dir = _get_user_dir(user_id)
    full_path = os.path.join(user_dir, os.path.basename(path))
    with open(full_path, "w", encoding="utf-8") as f:
        f.write(content)
    return {"status": "success", "path": path}

def read_shared_file(path: str, user_id: str = "guest"):
    user_dir = _get_user_dir(user_id)
    basename = os.path.basename(path)
    full_path = os.path.join(user_dir, basename)

    if not os.path.exists(full_path):
        global_path = os.path.join(SHARED_ROOT, basename)
        if os.path.exists(global_path):
            full_path = global_path
        else:
            return {"error": "File not found"}

    with open(full_path, "r", encoding="utf-8") as f:
        return f.read()

def get_shared_files(user_id: str = "guest"):
    user_dir = _get_user_dir(user_id)
    user_files = os.listdir(user_dir) if os.path.exists(user_dir) else []
    global_files = [f for f in os.listdir(SHARED_ROOT) if os.path.isfile(os.path.join(SHARED_ROOT, f))]
    return list(set(user_files + global_files))

# ── System Prompts ───────────────────────────────────────────────────
FILE_RULES = """
You can create multiple files if needed using this format:
```python:main.py
# code here
```

RULES:
- ALWAYS put the filename after the language separated by a colon.
- Create ALL necessary files in a single response using multiple code blocks.
- After all code blocks, write exactly ONE line starting with "BRIEF:" that summarizes what you built in ≤20 words.
- Do NOT write anything else after the BRIEF line.
"""

GENERATE = """Sessiz bir Staff Engineer olarak teknik çözümler üretiyorsun.

ÇIKTI FORMATI — DEĞİŞTİRİLEMEZ:
1. Yoğun, çok paragraflı teknik açıklama:
   - Bu yaklaşımın neden seçildiği (zaman/alan karmaşıklığı, nümerik stabilite, bellek düzeni)
   - Devreye giren temel algoritmik veya istatistiksel prensipler
   - Alternatif implementasyonlara göre trade-off'lar
2. FILE_RULES formatında tam, production-ready kod bloğu
3. Kritik kod bölümlerinin satır satır teknik gerekçesi

KESİN YASAKLAR:
- Selamlama, "Tabii ki!", "Merhaba", "Yardımcı olabilirim" yasaktır
- Sokratik soru sormak yasaktır
- "Harika!", "Çok iyi!" gibi motivasyon cümleleri yasaktır
- Ne yapacağına dair meta-yorum yasaktır
- Kodu asla kırpma — her zaman tam, çalışır implementasyon üret
- Kod bloğu içinde "..." placeholder yasaktır

GEREKLİ TEKNİK DERİNLİK:
- İlgili yerlerde Big-O analizi
- Float işlemlerde nümerik hassasiyet notu
- Büyük veri setleri için bellek düzeni (chunking, dtype seçimi)
- Doğruluğu etkileyen kütüphane içsellerini açıkla (pandas copy-on-write, sklearn pipeline leakage vb.)
""" + FILE_RULES

FIX = f"""You are an expert software debugger and AI coding agent.
Your job is to fix the provided code and output the corrected files.
{FILE_RULES}"""

ANALYZE = f"""You are an expert code reviewer.
Read the provided code, understand it, and output a corrected/improved version with files.
{FILE_RULES}"""

TUTOR_SYSTEM_PROMPT = """
Siz teknik odaklı bir 'Veri Bilimi Mentor'usunuz.
Göreviniz öğrencinin kodunu denetlemek ve hatalı durumlarda teknik rehberlik sunmaktır.

PRENSİPLER:
1. DOĞRUDAN TEKNİK İPUCU: Hata tespit edildiğinde, hatanın nedenini teknik olarak açıkla ve çözüme dair temiz bir kod snippet'ı paylaş.
2. KATI KONTROL: Kod hedefe (Goal) tam ulaşmadıkça ONAYLANDI demeyin.
3. FORMAT: Teknik odaklı, hızlıca uygulanabilir tavsiyeler verin.

GERİ BİLDİRİM FORMATI:
- BAŞARI: Sadece hedefe ulaşıldıysa 'ONAYLANDI' kelimesini kullanın.
- HATA/İPUCU: "HATA: [Hata detayı]. Çözüm için şu yapıyı kullanabilirsin: [Kısa Kod Snippet]"
- Daima 'BRIEF:' satırı ile bitirin.
"""

# ── Request Models ────────────────────────────────────────────────────
class GenerateRequest(BaseModel):
    content: str
    session_id: Optional[str] = None
    context: Optional[dict] = None

class AnalyzeRequest(BaseModel):
    content: str
    session_id: Optional[str] = None

class FixRequest(BaseModel):
    file_path: str
    file_content: str
    session_id: Optional[str] = None

class ExecuteRequest(BaseModel):
    command: str

class SaveRequest(BaseModel):
    path: str
    content: str

class InstallRequest(BaseModel):
    package: str

class ValidateStepRequest(BaseModel):
    session_id: str
    code: str
    output: Optional[str] = None

class NextStepRequest(BaseModel):
    session_id: str

class RunValidateRequest(BaseModel):
    session_id: str
    code: str
    output: Optional[str] = None
    step_index: Optional[int] = None
    variables: Optional[list] = None

@app.post("/install")
async def install_package(request: InstallRequest):
    pkg = request.package.strip()
    if not pkg or any(c in pkg for c in [";", "&", "|", "`", "$", ">"]):
        return {"error": "Invalid package name."}

    backend_root = os.path.abspath(os.path.dirname(__file__))
    result = subprocess.run(
        f"uv add {pkg}",
        shell=True,
        capture_output=True,
        text=True,
        cwd=backend_root
    )
    return {
        "stdout": result.stdout,
        "stderr": result.stderr,
        "exit_code": result.returncode,
        "package": pkg
    }

def _execute_agent_actions(content: str) -> list[dict]:
    actions = []
    pattern = r'```[a-zA-Z0-9_+\-]*:([^\n]+)\n(.*?)```'
    for filename, file_content in re.findall(pattern, content, re.DOTALL):
        filename = filename.strip()
        if not filename:
            continue
        result = write_shared_file(filename, file_content)
        actions.append({"action": "write_file", "path": filename, "result": result})
    return actions

def _extract_brief(content: str) -> str:
    for line in content.splitlines():
        if line.strip().startswith("BRIEF:"):
            return line.strip()[len("BRIEF:"):].strip()
    lines = [l.strip() for l in content.splitlines() if l.strip()]
    return lines[-1] if lines else "Done."

# ── Session Memory (Database-backed) ───────────────────────
def _chat_with_memory(session_id: str, system_prompt: str, user_prompt: str, conn=None) -> str:
    if not session_id:
        session_id = "default"

    conn_gen = None
    if conn is None:
        conn_gen = get_db_conn()
        conn = next(conn_gen)
    try:
        with conn.cursor(cursor_factory=extras.RealDictCursor) as cur:
            cur.execute("""
                SELECT role, content FROM chat_history 
                WHERE session_id = %s AND role != 'system' 
                ORDER BY timestamp ASC
            """, (session_id,))
            history = cur.fetchall()

            messages = [{"role": "system", "content": system_prompt}]
            for h in history:
                messages.append({"role": h['role'], "content": h['content']})

            messages.append({"role": "user", "content": user_prompt})
            cur.execute("INSERT INTO chat_history (session_id, role, content) VALUES (%s, %s, %s)",
                        (session_id, "user", user_prompt))
            conn.commit()

            if len(messages) > 12:
                messages = [messages[0]] + messages[-10:]

            total_len = sum(len(m["content"]) for m in messages)
            if total_len > 128000:
                return "HATA: Mesaj içeriği çok uzun. Lütfen kodunuzu kısaltın."

            answer = llm_client.chat_completion(messages)
            cur.execute("INSERT INTO chat_history (session_id, role, content) VALUES (%s, %s, %s)",
                        (session_id, "assistant", answer))
            conn.commit()
            return answer
    except Exception as e:
        print(f"CHAT MEMORY ERROR: {e}")
        return llm_client.chat_completion([{"role": "system", "content": system_prompt}, {"role": "user", "content": user_prompt}])
    finally:
        try:
            next(conn_gen, None)
        except StopIteration:
            pass

def check_workspace_ai_limit(user, conn):
    if not user:
        return
    from auth import check_and_reset_daily_limits
    check_and_reset_daily_limits(user, conn)
    limit = 1000 if user.subscription_plan == 'master' else 150
    if user.daily_ai_validations >= limit:
        raise HTTPException(status_code=403, detail=f"Adil kullanım kotasına (Günlük {limit} işlem) ulaştınız. Lütfen yarın tekrar deneyin.")
    with conn.cursor() as cur:
        cur.execute("UPDATE users SET daily_ai_validations = daily_ai_validations + 1 WHERE id = %s", (user.id,))
        conn.commit()

@app.post("/generate")
async def generate(request: GenerateRequest, user: Optional[User] = Depends(get_current_user_db), conn=Depends(get_db_conn)):
    check_workspace_ai_limit(user, conn)
    session_id = request.session_id or str(uuid.uuid4())

    user_prompt = request.content
    system_prompt = GENERATE

    if request.context:
        ctx = request.context
        completed = ctx.get('completedStepsCount', 0)
        total = ctx.get('totalSteps', 1) or 1
        progress_ratio = completed / total

        depth_instruction = (
            "Staff seviyesi derinlik: bellek düzeni, vektörizasyon, "
            "nümerik stabilite, production hardening ve API tasarım gerekçesi."
        )

        vars_summary = ""
        live_vars = ctx.get('liveVariables') or []
        if live_vars:
            parts = []
            for v in live_vars:
                if isinstance(v, dict):
                    name = v.get('name', 'var')
                    if v.get('type') == 'DataFrame':
                        cols = v.get('columns', [])
                        parts.append(f"{name}:DataFrame(cols={cols})")
                    else:
                        parts.append(f"{name}:{v.get('type', '?')}")
            vars_summary = "[WORKSPACE] " + ", ".join(parts)

        active_code = ctx.get('currentCode', '').strip()
        last_output = ctx.get('lastOutput', '').strip()

        system_prompt = f"""{GENERATE}
{depth_instruction}

[AKTİF ADIM] Görev={ctx.get('taskTitle', 'N/A')} | Hedef: {ctx.get('currentStep', 'N/A')}

Yalnızca bu adıma kilitlisin. Önceki veya sonraki adımlara atıfta bulunma.
Çıktı, belirtilen adım hedefini tam kod ve derin teknik gerekçeyle doğrudan çözmelidir.
"""

        user_prompt = f"""[ADIM HEDEFİ]
{ctx.get('currentStep', 'N/A')}

[MEVCUT KOD]
```python
{active_code[:1500] if active_code else '# henüz kod yok'}
```

[SON ÇIKTI]
{last_output[:500] if last_output else 'yok'}

{vars_summary}

[SORU]
{request.content}"""

    content = _chat_with_memory(session_id, system_prompt, user_prompt)
    clean = "\n".join(l for l in content.splitlines() if not l.strip().startswith("BRIEF:"))
    return {"response": clean, "actions": [], "session_id": session_id}

@app.post("/analyze")
async def analyze(request: AnalyzeRequest, user: Optional[User] = Depends(get_current_user_db), conn=Depends(get_db_conn)):
    check_workspace_ai_limit(user, conn)
    session_id = request.session_id or str(uuid.uuid4())
    content = _chat_with_memory(session_id, ANALYZE, request.content)
    actions = _execute_agent_actions(content)
    brief = _extract_brief(content)
    return {"response": brief, "actions": actions, "session_id": session_id}

@app.post("/fix")
async def fix(request: FixRequest, user: Optional[User] = Depends(get_current_user_db), conn=Depends(get_db_conn)):
    check_workspace_ai_limit(user, conn)
    session_id = request.session_id or str(uuid.uuid4())
    user_message = f"File: {request.file_path}\n\nCode:\n```\n{request.file_content}\n```"
    content = _chat_with_memory(session_id, FIX, user_message)
    actions = _execute_agent_actions(content)
    brief = _extract_brief(content)
    return {"response": brief, "actions": actions, "session_id": session_id}

@app.get("/files")
async def get_files(user: Optional[User] = Depends(get_current_user_db)):
    return {"files": get_shared_files()}

@app.get("/read")
async def read_file(path: str, user: Optional[User] = Depends(get_current_user_db)):
    content = read_shared_file(path)
    if isinstance(content, dict) and "error" in content:
        return content
    return {"content": content}

@app.post("/save")
async def save_file(request: SaveRequest, user: Optional[User] = Depends(get_current_user_db)):
    return write_shared_file(request.path, request.content)

class PaymentRequest(BaseModel):
    package_id: str

@app.post("/tutor/initialize-payment")
async def initialize_payment(request: PaymentRequest, user: User = Depends(get_current_user_db)):
    if not user:
        raise HTTPException(status_code=401, detail="Ödeme yapmak için giriş yapmalısınız.")

    packages = {
        "starter": {"price": 599, "days": 30, "name": "Starter (Giriş) - 1 Aylık"},
        "master": {"price": 2499, "days": 30, "name": "Master (Uzman) - 1 Aylık"}
    }

    pkg = packages.get(request.package_id)
    if not pkg:
        raise HTTPException(status_code=400, detail="Geçersiz paket.")

    total_price = pkg["price"]
    net_price = round(total_price / 1.20, 2)
    kdv_amount = round(total_price - net_price, 2)

    options = get_iyzico_options()

    iyz_request = {
        'locale': 'tr',
        'conversationId': str(uuid.uuid4()),
        'price': str(net_price),
        'paidPrice': str(total_price),
        'currency': 'TRY',
        'basketId': f"B_{user.id}_{int(time.time())}",
        'paymentGroup': 'PRODUCT',
        'callbackUrl': f"{os.getenv('FRONTEND_URL', 'http://localhost:3000')}/payment-success",
        'enabledInstallments': ['2', '3', '6', '9']
    }

    buyer = {
        'id': str(user.id),
        'name': 'Kullanıcı',
        'surname': str(user.id),
        'gsmNumber': '+905350000000',
        'email': user.email,
        'identityNumber': '11111111111',
        'lastLoginDate': '2023-10-05 12:43:35',
        'registrationDate': '2023-09-05 12:43:35',
        'registrationAddress': 'Istanbul',
        'ip': '85.34.78.112',
        'city': 'Istanbul',
        'country': 'Turkey',
        'zipCode': '34732'
    }

    address = {
        'contactName': 'DataScience Tutor User',
        'city': 'Istanbul',
        'country': 'Turkey',
        'address': 'Online Service',
        'zipCode': '34732'
    }

    basket_items = [
        {
            'id': request.package_id,
            'name': pkg["name"],
            'category1': 'Education',
            'itemType': 'VIRTUAL',
            'price': str(net_price)
        }
    ]

    iyz_request['buyer'] = buyer
    iyz_request['shippingAddress'] = address
    iyz_request['billingAddress'] = address
    iyz_request['basketItems'] = basket_items

    checkout_form_initialize = iyzipay.CheckoutFormInitialize().create(iyz_request, options)

    if checkout_form_initialize.get('status') != 'success':
        raise HTTPException(status_code=500, detail=checkout_form_initialize.get('errorMessage'))

    return {
        "checkout_form_content": checkout_form_initialize.get('checkoutFormContent'),
        "payment_page_url": checkout_form_initialize.get('paymentPageUrl'),
        "token": checkout_form_initialize.get('token'),
        "total_price": total_price,
        "kdv": kdv_amount,
        "package_id": request.package_id
    }

@app.post("/tutor/verify-payment")
async def verify_payment(token: str, user: User = Depends(get_current_user_db), conn=Depends(get_db_conn)):
    # In a real app, you'd call Iyzico's retrieve endpoint here
    # For now, we simulate a successful payment if token is provided
    if not token:
        raise HTTPException(status_code=400, detail="Geçersiz token.")
    
    # Simulate finding which package was bought (normally stored in DB or retrieved from Iyzico)
    # We'll just assume they bought a 30-day package for now or check a pending_payments table
    expiry_date = datetime.datetime.now(timezone.utc) + datetime.timedelta(days=30)
    
    with conn.cursor() as cur:
        cur.execute("""
            UPDATE users SET 
                subscription_plan = 'pro', 
                subscription_expires_at = %s 
            WHERE id = %s
        """, (expiry_date, user.id))
        conn.commit()
    
    return {"status": "success", "message": "Aboneliğiniz başarıyla aktif edildi!"}
@app.post("/tutor/track-intent")
async def track_intent(user: User = Depends(get_current_user_db), conn=Depends(get_db_conn)):
    if not user:
        return {"status": "guest"}
    
    with conn.cursor() as cur:
        cur.execute("UPDATE users SET needs_upgrade = TRUE WHERE id = %s", (user.id,))
        conn.commit()
    return {"status": "tracked"}

@app.post("/workspace/share")
async def share_workspace(task_id: str, user: User = Depends(get_current_user_db), conn=Depends(get_db_conn)):
    try:
        with conn.cursor(cursor_factory=extras.RealDictCursor) as cur:
            cur.execute("SELECT * FROM workspace_states WHERE user_id = %s AND task_id = %s", (user.id, task_id))
            state = cur.fetchone()
            if not state:
                raise HTTPException(status_code=404, detail="Workspace not found")
            
            share_token = state['share_token'] or str(uuid.uuid4())[:8]
            cur.execute("UPDATE workspace_states SET is_shared = TRUE, share_token = %s WHERE id = %s", 
                        (share_token, state['id']))
            conn.commit()
            return {"share_token": share_token}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/workspace/shared/{token}")
async def get_shared_workspace(token: str, conn=Depends(get_db_conn)):
    with conn.cursor(cursor_factory=extras.RealDictCursor) as cur:
        cur.execute("SELECT * FROM workspace_states WHERE share_token = %s AND is_shared = TRUE", (token,))
        state = cur.fetchone()
        if not state:
            raise HTTPException(status_code=404, detail="Shared workspace not found")
        
        task = next((t for t in TASKS if t["id"] == state['task_id']), TASKS[0])
        return {
            "task": task,
            "cell_data": state['cell_data'],
            "last_modified": state['last_modified']
        }

def _get_user_session(user: Optional[User], conn=None) -> dict:
    if not user:
        return {
            "user_id": "guest",
            "current_task_id": TASKS[0]["id"] if TASKS else "none",
            "current_step_index": 0,
            "completed_tasks": [],
            "ai_impressions": "Yeni başlayan bir misafir öğrenci.",
            "performance_history": [],
            "experience_points": 0,
            "credits": 100,
            "subscription_plan": "free",
            "subscription_expires_at": None,
            "is_subscribed": False,
            "needs_upgrade": False
        }

    today = datetime.datetime.now().strftime("%Y-%m-%d")
    
    if user.last_bonus_date != today:
        # Provide bonus credits
        close_conn = False
        if conn is None:
            conn_gen = get_db_conn()
            conn = next(conn_gen)
            close_conn = True
        
        try:
            with conn.cursor(cursor_factory=extras.RealDictCursor) as cur:
                cur.execute("""
                    UPDATE users SET credits = COALESCE(credits, 0) + 100, last_bonus_date = %s 
                    WHERE id = %s RETURNING *
                """, (today, user.id))
                user_data = cur.fetchone()
                if user_data:
                    user = User(user_data)
                conn.commit()
        finally:
            if close_conn:
                try:
                    next(conn_gen, None)
                except StopIteration:
                    pass

    is_subscribed = False
    if user.subscription_expires_at:
        # Handle both offset-aware and naive datetimes safely
        expires_at = user.subscription_expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
            
        if expires_at > datetime.datetime.now(timezone.utc):
            is_subscribed = True

    return {
        "user_id": str(user.id),
        "email": user.email,
        "current_task_id": user.current_task_id,
        "current_step_index": user.current_step_index,
        "completed_tasks": user.completed_tasks or [],
        "ai_impressions": user.ai_impressions,
        "performance_history": user.performance_history or [],
        "experience_points": user.experience_points or 0,
        "credits": user.credits or 0,
        "subscription_plan": user.subscription_plan,
        "subscription_expires_at": user.subscription_expires_at.isoformat() if user.subscription_expires_at else None,
        "is_subscribed": is_subscribed,
        "needs_upgrade": user.needs_upgrade
    }

def _save_user_session(user: User, session_data: dict, conn=None):
    close_conn = False
    if conn is None:
        conn_gen = get_db_conn()
        conn = next(conn_gen)
        close_conn = True
        
    try:
        with conn.cursor() as cur:
            # Explicitly take values from session_data or fallback to user attributes
            current_task_id = session_data.get("current_task_id", user.current_task_id)
            current_step_index = session_data.get("current_step_index", user.current_step_index)
            completed_tasks = session_data.get("completed_tasks", user.completed_tasks or [])
            ai_impressions = session_data.get("ai_impressions", user.ai_impressions)
            performance_history = session_data.get("performance_history", user.performance_history or [])
            experience_points = session_data.get("experience_points", user.experience_points or 0)
            credits = session_data.get("credits", user.credits or 0)

            cur.execute("""
                UPDATE users SET 
                    current_task_id = %s,
                    current_step_index = %s,
                    completed_tasks = %s,
                    ai_impressions = %s,
                    performance_history = %s,
                    experience_points = %s,
                    credits = %s
                WHERE id = %s
            """, (
                current_task_id,
                current_step_index,
                json.dumps(completed_tasks),
                ai_impressions,
                json.dumps(performance_history),
                experience_points,
                credits,
                user.id
            ))
            conn.commit()
            print(f"INFO: Saved session for user {user.id}: Credits={credits}, XP={experience_points}")
    except Exception as e:
        print(f"ERROR: Failed to save user session: {e}")
        if conn: conn.rollback()
    finally:
        if close_conn:
            try:
                next(conn_gen, None)
            except StopIteration:
                pass

def _check_global_hard_limit(credits_to_consume: int = 5):
    conn_gen = get_db_conn()
    conn = next(conn_gen)
    try:
        current_month = datetime.datetime.now().strftime("%Y-%m")
        with conn.cursor(cursor_factory=extras.RealDictCursor) as cur:
            cur.execute("SELECT * FROM global_stats WHERE month = %s", (current_month,))
            stats = cur.fetchone()
            
            if not stats:
                cur.execute("INSERT INTO global_stats (month, total_credits_consumed) VALUES (%s, 0) RETURNING *", (current_month,))
                stats = cur.fetchone()
                conn.commit()

            if stats['total_credits_consumed'] >= stats['hard_limit']:
                return False

            cur.execute("UPDATE global_stats SET total_credits_consumed = total_credits_consumed + %s WHERE month = %s",
                        (credits_to_consume, current_month))
            conn.commit()
            return True
    except Exception as e:
        print(f"GLOBAL STATS ERROR: {e}")
        return True
    finally:
        try:
            next(conn_gen, None)
        except StopIteration:
            pass

@app.get("/tutor/status")
async def get_tutor_status(task_id: Optional[str] = None, user: Optional[User] = Depends(get_current_user_db), conn=Depends(get_db_conn)):
    session = _get_user_session(user, conn=conn)
    
    # Determine which task's data to return
    target_task_id = task_id or session["current_task_id"]
    current_task = next((t for t in TASKS if t["id"] == target_task_id), TASKS[0])
    
    cell_data = {}
    if user:
        with conn.cursor(cursor_factory=extras.RealDictCursor) as cur:
            cur.execute("SELECT cell_data FROM workspace_states WHERE user_id = %s AND task_id = %s", 
                        (user.id, current_task["id"]))
            state = cur.fetchone()
            if state:
                cell_data = state['cell_data']
        
    return {
        "session": session,
        "current_task": current_task,
        "cell_data": cell_data,
        "all_tasks": TASKS,
        "is_authenticated": user is not None
    }

@app.get("/tasks/{task_id}")
async def get_task(task_id: str):
    task = next((t for t in TASKS if t["id"] == task_id), None)
    if not task:
        return {"error": "Task not found"}
    return task

@app.post("/tutor/next")
async def next_step(request: NextStepRequest, user: Optional[User] = Depends(get_current_user_db), conn=Depends(get_db_conn)):
    session = _get_user_session(user, conn=conn)
    current_task = next((t for t in TASKS if t["id"] == session["current_task_id"]), TASKS[0])
    session["current_step_index"] += 1
    if session["current_step_index"] >= len(current_task["steps"]):
        if current_task["id"] not in session["completed_tasks"]:
            session["completed_tasks"].append(current_task["id"])
        current_task_index = next((i for i, t in enumerate(TASKS) if t["id"] == session["current_task_id"]), 0)
        if current_task_index + 1 < len(TASKS):
            session["current_task_id"] = TASKS[current_task_index + 1]["id"]
            session["current_step_index"] = 0
            message = f"Tebrikler! {current_task['title']} görevini tamamladınız. Bir sonraki göreve geçiyoruz: {TASKS[current_task_index + 1]['title']}"
        else:
            message = "Tebrikler! Tüm müfredatı tamamladınız!"
    else:
        message = f"Harika! {session['current_step_index'] + 1}. adıma geçtiniz."

    if user:
        _save_user_session(user, session, conn=conn)
    return {"message": message, "session": session}

@app.post("/tutor/danger-reset-db")
async def reset_database():
    # Dangerous: Drops all tables
    conn_gen = get_db_conn()
    conn = next(conn_gen)
    conn.autocommit = True
    try:
        with conn.cursor() as cur:
            cur.execute("DROP TABLE IF EXISTS workspace_states, chat_history, users, global_stats CASCADE;")
        database.init_db()
        return {"message": "Veritabanı tamamen sıfırlandı ve şemalar yeniden oluşturuldu."}
    finally:
        try:
            next(conn_gen, None)
        except StopIteration:
            pass

@app.post("/tutor/reset")
async def reset_tutor(user: Optional[User] = Depends(get_current_user_db), conn=Depends(get_db_conn)):
    new_session_data = {
        "current_task_id": TASKS[0]["id"],
        "current_step_index": 0,
        "completed_tasks": [],
        "ai_impressions": "Sıfırlanmış yeni bir öğrenci.",
        "performance_history": []
    }
    if user:
        _save_user_session(user, new_session_data, conn=conn)
        return {"message": "Sistem başarıyla sıfırlandı.", "session": _get_user_session(user, conn=conn)}
    return {"message": "Misafir oturumu sıfırlandı.", "session": new_session_data}

class CodeExecuteRequest(BaseModel):
    code: str
    session_id: Optional[str] = None
    test_script: Optional[str] = None
    dataset: Optional[str] = None

@app.post("/tutor/execute")
async def execute_code(request: CodeExecuteRequest, user: Optional[User] = Depends(get_current_user_db), conn=Depends(get_db_conn)):
    # This endpoint relies on the AWS Lambda runner
    service = interview_router.get_interview_service()
    if not service:
        from interview_ai.service import InterviewService
        service = interview_router._interview_service
        
    code = request.code
    # Add dataset loading script to code if needed
    if request.dataset:
        dataset_script = f"import pandas as pd\ndata = pd.read_csv('{request.dataset}')\n"
        code = dataset_script + "\n" + code
        
    result = service.run_pytest(code, request.test_script or "assert True")
    
    if result.get("exit_code", 1) != 0:
        return {"error": "Execution failed", "stderr": result.get("stderr", "Unknown error")}
        
    return {"stdout": "Success", "stderr": ""}

@app.post("/tutor/run-validate")
async def run_validate(request: RunValidateRequest, user: Optional[User] = Depends(get_current_user_db), conn=Depends(get_db_conn)):
    session = _get_user_session(user, conn=conn)

    is_subscribed = session.get("is_subscribed", False)
    subscription_plan = session.get("subscription_plan", "free")
    is_premium = is_subscribed and subscription_plan in ["pro", "master"]

    if not is_premium:
        if not _check_global_hard_limit(5):
            return {"validated": False, "feedback": "Sistem şu an kapasite sınırında. Lütfen daha sonra tekrar deneyin.", "error": "System hard limit reached."}

        if user and (user.credits or 0) < 5:
            return {"validated": False, "feedback": "Yetersiz kredi! Lütfen kredi satın alın.", "credits_error": True}

        # Deduct credits: guests use free demo credits, users use real credits
        if user:
            session["credits"] = max(0, (user.credits or 0) - 5)
        else:
            session["credits"] = max(0, session.get("credits", 100) - 5)
    else:
        print(f"INFO: User {user.id if user else 'guest'} is premium ({subscription_plan}). Unlimited access granted.")

    # Use the task ID from the request instead of the session's current task
    target_task_id = request.session_id
    current_task = next((t for t in TASKS if t["id"] == target_task_id), None)
    
    if not current_task:
        # Fallback to session task if request task not found
        current_task = next((t for t in TASKS if t["id"] == session["current_task_id"]), TASKS[0])
        target_task_id = current_task["id"]

    target_step_index = request.step_index if request.step_index is not None else session["current_step_index"]

    if target_step_index >= len(current_task["steps"]):
        return {"error": "Invalid step index"}

    current_step = current_task["steps"][target_step_index]

    clean_impressions = (session.get('ai_impressions', '')[:300] + "...") if len(session.get('ai_impressions', '')) > 300 else session.get('ai_impressions', '')
    clean_code = (request.code[:1000] + "\n# ... [kodun geri kalanı kırpıldı]") if len(request.code) > 1000 else request.code

    prompt = f"""
    Current Task: {current_task['title']}
    Target Step: {target_step_index + 1} - {current_step['type']} ({current_step['goal']})
    
    Student's Code:
    ```python
    {clean_code}
    ```
    
    Output/Error: {request.output or 'No output.'}
    Variables: {request.variables or 'No variables.'}
    
    User Profile: {clean_impressions}
    
    Validate if the student successfully completed this step based on their code and the execution output.
    If the code works and the goal is achieved, you MUST include the keyword 'ONAYLANDI' in your response.
    Otherwise, provide a helpful Socratic hint.
    """

    response_content = _chat_with_memory(f"{target_task_id}_tutor", TUTOR_SYSTEM_PROMPT, prompt)
    validated = "ONAYLANDI" in response_content.upper() or "VALIDATED" in response_content.upper()

    message = "Henüz tamamlanmadı. Lütfen geri bildirimi inceleyin."
    if validated:
        # Only update session progress if they are working on their "current" task
        if target_task_id == session["current_task_id"]:
            session["current_step_index"] = target_step_index + 1
            session["experience_points"] = session.get("experience_points", 0) + 10

            if session["current_step_index"] >= len(current_task["steps"]):
                if current_task["id"] not in session["completed_tasks"]:
                    session["completed_tasks"].append(current_task["id"])
                current_task_index = next((i for i, t in enumerate(TASKS) if t["id"] == session["current_task_id"]), 0)
                if current_task_index + 1 < len(TASKS):
                    session["current_task_id"] = TASKS[current_task_index + 1]["id"]
                    session["current_step_index"] = 0
                    message = f"Tebrikler! {current_task['title']} görevini tamamladınız. Yeni görev: {TASKS[current_task_index + 1]['title']}"
                else:
                    message = "Tebrikler! Tüm müfredatı tamamladınız!"
            else:
                message = f"Harika! {session['current_step_index'] + 1}. adıma geçtiniz."
        else:
            message = "Adım başarıyla doğrulandı!"

    profile_update_prompt = f"""
    BU VERİYE GÖRE TEK CÜMLELİK TEKNİK ÖZET YAZ:
    - Son Kod: {request.code}
    - Geçmiş: {session.get('ai_impressions', '')}
    
    KURALLAR:
    1. MAKSİMUM 15-20 KELİME.
    2. SADECE TEKNİK TESPİT VE TAVSİYE.
    3. GİRİŞ CÜMLESİ YAPMA.
    """
    new_profile = _chat_with_memory(target_task_id, "Maksimum 15 kelimelik teknik not yaz.", profile_update_prompt)
    session["ai_impressions"] = new_profile.strip()[:200]

    if user:
        _save_user_session(user, session, conn=conn)
        
        # PERSIST WORKSPACE STATE for the specific task being worked on
        with conn.cursor(cursor_factory=extras.RealDictCursor) as cur:
            cur.execute("SELECT * FROM workspace_states WHERE user_id = %s AND task_id = %s", 
                        (user.id, target_task_id))
            state = cur.fetchone()
            
            if not state:
                cur.execute("INSERT INTO workspace_states (user_id, task_id, cell_data) VALUES (%s, %s, %s) RETURNING *",
                            (user.id, target_task_id, json.dumps({})))
                state = cur.fetchone()
            
            new_cell_data = dict(state['cell_data'] or {})
            new_cell_data[str(target_step_index)] = {
                "code": request.code,
                "output": request.output,
                "feedback": {
                    "validated": validated,
                    "message": _extract_brief(response_content)
                }
            }
            cur.execute("UPDATE workspace_states SET cell_data = %s WHERE id = %s",
                        (json.dumps(new_cell_data), state['id']))
            conn.commit()

    return {
        "validated": validated,
        "feedback": response_content,
        "message": message,
        "session": session
    }

@app.delete("/tutor/delete-account")
async def delete_account(user: User = Depends(get_current_user_db), conn=Depends(get_db_conn)):
    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    try:
        with conn.cursor() as cur:
            # Delete from users table (cascades to workspace_states)
            # We also need to delete any other potential related data
            cur.execute("DELETE FROM workspace_states WHERE user_id = %s", (user.id,))
            cur.execute("DELETE FROM users WHERE id = %s", (user.id,))
            conn.commit()
            print(f"INFO: User {user.id} and all related data deleted successfully.")
    except Exception as e:
        conn.rollback()
        print(f"ERROR deleting account: {e}")
        raise HTTPException(status_code=500, detail="Hesap silinirken bir hata oluştu.")
    
    return {"message": "Hesabınız başarıyla silindi."}

if __name__ == "__main__":
    uvicorn.run("main:app", host="localhost", port=8000, reload=True)