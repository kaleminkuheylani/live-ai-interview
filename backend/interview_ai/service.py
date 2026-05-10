import json
import logging
from typing import Dict, Any, Optional
from .library import INTERVIEW_LIBRARY, InterviewQuestion, Difficulty
import subprocess
import os
from skill_graph.persistence import load_mastery_state, save_mastery_state, load_user_graph_state, save_user_graph_state, save_attempt
from skill_graph.ml_layer import BKTEngine
from skill_graph.models import AttemptResult

logger = logging.getLogger(__name__)

class InterviewService:
    def __init__(self, llm_client, db_conn):
        self.llm = llm_client
        self.conn = db_conn

    def get_random_question(self, topic: str = "Machine Learning", step: int = 1) -> InterviewQuestion:
        # Scale difficulty based on step (1-4)
        if step <= 1:
            difficulty = Difficulty.BEGINNER
        elif step <= 3:
            difficulty = Difficulty.INTERMEDIATE
        else:
            difficulty = Difficulty.ADVANCED

        filtered = [q for q in INTERVIEW_LIBRARY if q.difficulty == difficulty]
        if not filtered:
            # Fallback to intermediate if advanced not found, etc.
            filtered = [q for q in INTERVIEW_LIBRARY if q.difficulty == Difficulty.INTERMEDIATE]
        
        import random
        return random.choice(filtered or INTERVIEW_LIBRARY)

    def run_pytest(self, code: str, test_script: str) -> Dict[str, Any]:
        """Runs pytest on the provided code and test script using Modal.com."""
        import os
        import requests
        
        webhook_url = os.getenv("MODAL_WEBHOOK_URL")
        if not webhook_url:
            return {
                "exit_code": 1, 
                "stderr": "Sunucu güvenliği sebebiyle yerel kod çalıştırma kapatılmıştır. Lütfen .env dosyasında MODAL_WEBHOOK_URL ayarını yapınız."
            }
            
        try:
            payload = {
                "code": code,
                "test_script": test_script
            }
            
            print("DEBUG: Sending code to Modal.com...")
            response = requests.post(webhook_url, json=payload, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                return data
            else:
                error_msg = response.text
                print(f"DEBUG: Modal Execution Error: {error_msg}")
                return {"exit_code": 1, "stderr": f"Modal Error: {error_msg}"}
        except Exception as e:
            print(f"DEBUG: Modal Invocation Error: {e}")
            return {"exit_code": 1, "stderr": str(e)}

    async def generate_refinement_task(self, topic: str, user_code: str, step: int) -> str:
        """Asks the user to improve or extend their current code."""
        prompt = f"""
        Kullanıcı şu ana kadar bir Machine Learning problemi için şu kodu yazdı:
        ```python
        {user_code}
        ```
        
        Konu: {topic}
        Mülakat Adımı: {step}/4
        
        Lütfen kullanıcıdan bu kodu GELİŞTİRMESİNİ veya yeni bir özellik EKLEMESİNİ iste (Örn: Regularization ekle, Outlier kontrolü yap, Cross-validation entegre et).
        Sadece yeni görevi açıklayan kısa ve net bir mülakat sorusu dön.
        Görevi kumulatif bir gelişim olarak kurgula.
        Sadece metni dön, kod verme.
        """
        response = self.llm.chat_completion([{"role": "user", "content": prompt}], temperature=0.0)
        return response.strip()

    def check_syntax(self, code: str) -> Optional[str]:
        """Checks for basic Python syntax errors."""
        try:
            compile(code, "<string>", "exec")
            return None
        except SyntaxError as e:
            return f"Line {e.lineno}: {e.msg}"
        except Exception as e:
            return str(e)

    async def record_success(self, user_id: int, skill_id: str, challenge_id: str, xp_earned: int = 50):
        """Updates the skill graph mastery when an interview challenge is passed."""
        conn_gen = self.conn()
        conn = next(conn_gen)
        try:
            # 1. Update BKT
            mastery = load_mastery_state(conn, user_id, skill_id)
            if not mastery:
                mastery = BKTEngine.default_state(str(user_id), skill_id)
            
            new_mastery = BKTEngine.update(mastery, True) # Interview success = 100% correct
            save_mastery_state(conn, user_id, new_mastery)

            # 2. Update User State
            user_state = load_user_graph_state(conn, user_id)
            if challenge_id not in user_state.completed_challenges:
                user_state.completed_challenges.append(challenge_id)
            user_state.xp_total += xp_earned
            
            # Recalculate Unlocks (Mastery based)
            mastered_ids = {
                sid for sid, ms in user_state.mastery_states.items() 
                if ms.mastery_status == "mastered"
            }
            # We need the graph to check prerequisites.
            # For simplicity, we'll re-load from seed data or assume it's available.
            from skill_graph.graph import SkillGraph
            from skill_graph.seed_data import SKILL_NODES, SKILL_EDGES
            graph = SkillGraph()
            graph.load_from_seed(SKILL_NODES, SKILL_EDGES)
            
            unlocked = [
                n.skill_id for n in graph.get_all_nodes()
                if set(n.prerequisites).issubset(mastered_ids)
            ]
            user_state.unlocked_skills = unlocked
            
            save_user_graph_state(conn, user_id, user_state)

            # 3. Save Attempt
            attempt = AttemptResult(
                challenge_id=challenge_id,
                skill_id=skill_id,
                user_id=str(user_id),
                passed=True,
                score=xp_earned
            )
            save_attempt(conn, user_id, attempt)
            
        finally:
            next(conn_gen, None)

    async def _get_ai_response(self, prompt: str) -> str:
        """Helper to get text response from LLM."""
        if not self.llm:
            return "AI Mentor şu an ulaşılamaz durumda."
        response = self.llm.chat_completion([{"role": "user", "content": prompt}], temperature=0.0)
        return response.strip()

    async def generate_hint(self, topic: str, user_code: str, error: str) -> str:
        """Provides a human-friendly hint when tests fail."""
        prompt = f"""
        KONU: {topic}
        KULLANICI KODU:
        {user_code}
        
        HATA/TEST ÇIKTISI:
        {error}
        
        GÖREV: Kullanıcı testi geçemedi. Ona neden geçemediğiyle ilgili NAZİK, TEKNİK VE KISA bir ipucu ver. 
        Çözümü doğrudan yazma, sadece nereye bakması gerektiğini söyle.
        Maksimum 2 cümle.
        SADECE İPUCUNU YAZ.
        """
        return await self._get_ai_response(prompt)

    async def generate_conceptual_question(self, topic: str, user_code: str) -> str:
        """Asks a 'why' question after successful code execution."""
        prompt = f"""
        KONU: {topic}
        KULLANICI KODU:
        {user_code}
        
        GÖREV: Kullanıcının yazdığı kod teknik olarak doğru ve testlerden geçti. 
        Şimdi ona bu kodu neden bu şekilde yazdığına veya kullandığı yöntemin (örn: neden bu aktivasyon fonksiyonu, neden bu hiperparametre) avantajına dair TEK BİR kavramsal mülakat sorusu sor.
        Soru kısa ve düşündürücü olsun.
        SADECE SORU CÜMLESİNİ YAZ.
        """
        return await self._get_ai_response(prompt)
    async def evaluate_answer(self, topic: str, user_code: str, user_answer: str) -> str:
        """AI evaluates the user's conceptual answer."""
        prompt = f"""
        Konu: {topic}
        Kullanıcı Kodu:
        {user_code}
        
        Kullanıcının Açıklaması: {user_answer}
        
        Bu açıklamayı teknik olarak değerlendir. Eğer doğruysa kısa bir onay ve ek bilgi ver. 
        Yanlışsa nazikçe düzelt. Maksimum 2-3 cümle. Türkçe cevap ver.
        """
        return await self._get_ai_response(prompt)
