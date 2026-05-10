"""
Seed Data for the Skill Graph System.
=====================================
Contains the initial set of SkillNodes, SkillEdges, and Challenges
for the Data Science/ML curriculum.
"""

from .models import (
    Challenge,
    ChallengeType,
    DifficultyLevel,
    Hint,
    QuizOption,
    SkillEdge,
    SkillNode,
    TestCase,
)

# ── Skills ──────────────────────────────────────────────────────────

SKILL_NODES = [
    SkillNode(
        skill_id="python-basics",
        name="Python Temelleri",
        description="Python dilinin temel sözdizimi, veri tipleri ve kontrol yapıları.",
        difficulty=DifficultyLevel.BEGINNER,
        estimated_hours=4.0,
        topic_tags=["python", "programming"],
        challenge_ids=["py-001", "py-002"]
    ),
    SkillNode(
        skill_id="numpy-arrays",
        name="NumPy ile Vektörize İşlemler",
        description="Çok boyutlu diziler ve yüksek performanslı matematiksel hesaplamalar.",
        difficulty=DifficultyLevel.BEGINNER,
        estimated_hours=6.0,
        topic_tags=["numpy", "data-science"],
        challenge_ids=["np-001", "np-002"]
    ),
    SkillNode(
        skill_id="pandas-dataframes",
        name="Pandas Veri Manipülasyonu",
        description="Tablosal verilerin temizlenmesi, filtrelenmesi ve analizi.",
        difficulty=DifficultyLevel.INTERMEDIATE,
        estimated_hours=10.0,
        topic_tags=["pandas", "data-analysis"],
        challenge_ids=["pd-001", "pd-002", "pd-003"]
    ),
    SkillNode(
        skill_id="ml-fundamentals",
        name="Makine Öğrenmesi Temelleri",
        description="Gözetimli ve gözetimsiz öğrenme kavramları, model değerlendirme.",
        difficulty=DifficultyLevel.INTERMEDIATE,
        estimated_hours=12.0,
        topic_tags=["machine-learning", "theory"],
        challenge_ids=["ml-001", "ml-002"]
    ),
    SkillNode(
        skill_id="linear-regression",
        name="Lineer Regresyon",
        description="Sürekli değer tahmini ve model optimizasyonu.",
        difficulty=DifficultyLevel.INTERMEDIATE,
        estimated_hours=8.0,
        topic_tags=["regression", "supervised-learning"],
        challenge_ids=["lr-001"]
    ),
    SkillNode(
        skill_id="data-preprocessing",
        name="Veri Ön İşleme ve EDA",
        description="Pandas ve Scikit-learn ile veri temizleme ve keşifçi veri analizi.",
        difficulty=DifficultyLevel.BEGINNER,
        estimated_hours=6.0,
        topic_tags=["pandas", "eda", "preprocessing"],
        challenge_ids=["pipe-beg-001", "pipe-beg-002", "pipe-beg-003"]
    ),
    SkillNode(
        skill_id="feature-engineering",
        name="Özellik Mühendisliği",
        description="Yeni özellikler türetme ve kategorik verileri dönüştürme.",
        difficulty=DifficultyLevel.INTERMEDIATE,
        estimated_hours=8.0,
        topic_tags=["feature-engineering", "encoding"],
        challenge_ids=["pipe-beg-004", "pipe-int-001", "pipe-int-002"]
    ),
    SkillNode(
        skill_id="sklearn-pipelines",
        name="Sklearn Pipelines & Tuning",
        description="Makine öğrenmesi süreçlerini otomatikleştirme ve hiperparametre optimizasyonu.",
        difficulty=DifficultyLevel.INTERMEDIATE,
        estimated_hours=10.0,
        topic_tags=["sklearn", "pipeline", "hyperparameter-tuning"],
        challenge_ids=["pipe-beg-005", "pipe-int-003", "pipe-int-004", "pipe-int-005", "pipe-int-006", "pipe-adv-001"]
    ),
    SkillNode(
        skill_id="model-evaluation",
        name="Model Değerlendirme & Yorumlanabilirlik",
        description="Sınıflandırma ve regresyon metrikleri, model sonuçlarının SHAP ile yorumlanması.",
        difficulty=DifficultyLevel.INTERMEDIATE,
        estimated_hours=8.0,
        topic_tags=["evaluation", "shap", "metrics"],
        challenge_ids=["pipe-int-007", "pipe-int-008", "pipe-adv-002"]
    ),
    SkillNode(
        skill_id="deep-learning-basics",
        name="Derin Öğrenme Temelleri",
        description="TensorFlow ve Keras ile sinir ağları oluşturma, tf.data pipeline'ları.",
        difficulty=DifficultyLevel.ADVANCED,
        estimated_hours=15.0,
        topic_tags=["deep-learning", "tensorflow", "keras"],
        challenge_ids=["pipe-beg-006", "pipe-int-009", "pipe-int-010", "pipe-adv-003", "pipe-adv-004"]
    ),
    SkillNode(
        skill_id="mlops-production",
        name="MLOps ve Üretime Alma",
        description="MLflow ile deney takibi ve modelleri FastAPI üzerinden API olarak sunma.",
        difficulty=DifficultyLevel.ADVANCED,
        estimated_hours=12.0,
        topic_tags=["mlops", "mlflow", "fastapi", "production"],
        challenge_ids=["pipe-adv-005", "pipe-adv-006", "pipe-adv-007"]
    ),
]

# ── Edges ───────────────────────────────────────────────────────────

SKILL_EDGES = [
    SkillEdge(from_skill="python-basics", to_skill="numpy-arrays"),
    SkillEdge(from_skill="numpy-arrays", to_skill="pandas-dataframes"),
    SkillEdge(from_skill="pandas-dataframes", to_skill="ml-fundamentals"),
    SkillEdge(from_skill="ml-fundamentals", to_skill="linear-regression"),
    SkillEdge(from_skill="linear-regression", to_skill="data-preprocessing"),
    SkillEdge(from_skill="data-preprocessing", to_skill="feature-engineering"),
    SkillEdge(from_skill="feature-engineering", to_skill="sklearn-pipelines"),
    SkillEdge(from_skill="sklearn-pipelines", to_skill="model-evaluation"),
    SkillEdge(from_skill="model-evaluation", to_skill="deep-learning-basics"),
    SkillEdge(from_skill="deep-learning-basics", to_skill="mlops-production"),
]

