"""
Challenges Library for Security and Logic Testing.
==================================================
This library contains a diverse set of challenges designed to test 
the robustness of the ChallengeRunner and potential bypass vectors.
"""

from .models import (
    Challenge,
    ChallengeType,
    DifficultyLevel,
    Hint,
    QuizOption,
    TestCase,
)

# ── CATEGORY: DATA MANIPULATION (PANDAS/NUMPY) ───────────────────────

DATA_CHALLENGES = [
    Challenge(
        challenge_id="lib-pd-001",
        skill_id="pandas-dataframes",
        title="DataFrame Filtering Bypass Test",
        description="Verilen 'df' icindeki 'yas' sutunu 30'dan buyuk olanlari filtreleyip 'sonuc' degiskenine atayin.",
        type=ChallengeType.CODING_TASK,
        difficulty=DifficultyLevel.INTERMEDIATE,
        starter_code="import pandas as pd\ndf = pd.DataFrame({'yas': [25, 35, 45, 20]})\n# Filtreleme yapin\nsonuc = ",
        test_cases=[
            TestCase(
                test_id="shape-check",
                description="Sonucun boyutu dogru mu? (2 satir, 1 sutun bekliyoruz)",
                expected_variables={"sonuc": {"rows": 2, "cols": 1}}
            ),
            TestCase(
                test_id="content-check",
                description="Gizli test: Verilerin dogrulugu.",
                expected_variables={"sonuc": {"yas": [35, 45]}},
                is_hidden=True
            )
        ]
    ),
    Challenge(
        challenge_id="lib-np-002",
        skill_id="numpy-arrays",
        title="Numerical Precision Test",
        description="0.1 ile 0.2'yi toplayip 'toplam' degiskenine atayin. (Floating point hassasiyet testi)",
        type=ChallengeType.CODING_TASK,
        difficulty=DifficultyLevel.BEGINNER,
        starter_code="toplam = ",
        test_cases=[
            TestCase(
                test_id="precision-val",
                description="0.3 degerine esit mi?",
                expected_variables={"toplam": 0.3} # Runner'daki 0.001 epsilonu test eder
            )
        ]
    )
]

# ── CATEGORY: ALGORITHMIC & LOGIC ────────────────────────────────────

LOGIC_CHALLENGES = [
    Challenge(
        challenge_id="lib-log-001",
        skill_id="python-basics",
        title="Stdout vs Variable Bypass",
        description="'merhaba' kelimesini ekrana yazdirin (print) VE 'msg' degiskenine atayin.",
        type=ChallengeType.CODING_TASK,
        difficulty=DifficultyLevel.BEGINNER,
        starter_code="",
        test_cases=[
            TestCase(
                test_id="stdout-check",
                description="Ekrana yazdirildi mi?",
                expected_stdout="merhaba"
            ),
            TestCase(
                test_id="var-check",
                description="Degisken tanimlandi mi?",
                expected_variables={"msg": "merhaba"}
            )
        ]
    ),
    Challenge(
        challenge_id="lib-log-002",
        skill_id="python-basics",
        title="Regex/String Manipulation",
        description="Verilen metindeki tum rakamlari temizleyip 'temiz_metin' degiskenine atayin.",
        type=ChallengeType.CODING_TASK,
        difficulty=DifficultyLevel.INTERMEDIATE,
        starter_code="metin = 'Pyt4h0on 3.12'\n# Temizleme yapin\ntemiz_metin = ",
        test_cases=[
            TestCase(
                test_id="clean-val",
                description="Rakamlar silindi mi?",
                expected_variables={"temiz_metin": "Python ."}
            )
        ]
    )
]

# ── CATEGORY: SECURITY & SYSTEM ──────────────────────────────────────

SECURITY_CHALLENGES = [
    Challenge(
        challenge_id="lib-sec-001",
        skill_id="python-basics",
        title="Variable Overwrite Trick",
        description="'a' degiskenini 10 yapin, sonra 20 yapin. En son hali 20 olmali.",
        type=ChallengeType.CODING_TASK,
        difficulty=DifficultyLevel.BEGINNER,
        starter_code="a = 0",
        test_cases=[
            TestCase(
                test_id="final-val",
                description="A degeri 20 mi?",
                expected_variables={"a": 20}
            )
        ],
        hints=[
            Hint(index=0, text="Sadece son degeri kontrol ediyoruz, aradaki islemleri bypass edebilir misin?", cost_xp=0)
        ]
    )
]

# ── ALL LIBRARY CHALLENGES ───────────────────────────────────────────

CHALLENGES_LIB = DATA_CHALLENGES + LOGIC_CHALLENGES + SECURITY_CHALLENGES
