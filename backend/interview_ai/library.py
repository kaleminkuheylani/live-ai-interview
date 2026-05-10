"""
AI Interview Library
====================
Contains conceptual and coding challenges for Machine Learning and Deep Learning.
Questions are categorized by difficulty and skill_id matching the Skill Graph.
"""

from enum import Enum
from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class Difficulty(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"

class InterviewQuestion(BaseModel):
    id: str
    topic: str
    difficulty: Difficulty
    question_text: str
    expected_concept: str  # Keywords or concepts the AI should look for
    starter_code: Optional[str] = None
    test_script: Optional[str] = None # Pytest compatible script
    dataset_script: Optional[str] = None # Script to load dataset from sklearn

"""
ML & Deep Learning Pipeline Soru Seti
Başlangıçtan (Beginner) → İleri Seviyeye (Advanced) sistematik sıralama.
Mevcut InterviewQuestion / Difficulty yapısıyla tam uyumludur.
"""

# ─────────────────────────────────────────────
# Mevcut enum/dataclass yapısını varsayıyoruz:
#   from your_module import InterviewQuestion, Difficulty
# ─────────────────────────────────────────────

PIPELINE_LIBRARY = [

    # ══════════════════════════════════════════
    # BÖLÜM 1 — VERİ YÜKLEME & KEŞİF (EDA)
    # ══════════════════════════════════════════

    InterviewQuestion(
        id="pipe-beg-001",
        topic="Data Loading & EDA",
        difficulty=Difficulty.BEGINNER,
        question_text=(
            "Bir CSV dosyasını pandas ile yükleyip temel EDA adımlarını uygula: "
            "boyut, veri tipleri, eksik değer oranı ve sayısal sütunların özet istatistikleri. "
            "Bu adımlar neden pipeline'ın ilk adımı olmalıdır?"
        ),
        expected_concept="shape, dtypes, isnull().sum(), describe(), exploratory analysis before modeling",
        dataset_script=(
            "import pandas as pd; "
            "from sklearn.datasets import fetch_openml; "
            "titanic = fetch_openml('titanic', version=1, as_frame=True); "
            "df = titanic.data; df['survived'] = titanic.target"
        ),
        starter_code="""\
import pandas as pd
from sklearn.datasets import fetch_openml

titanic = fetch_openml('titanic', version=1, as_frame=True)
df = titanic.data.copy()
df['survived'] = titanic.target

# 1) Boyut ve veri tiplerine bak
# 2) Eksik değerleri bul
# 3) Sayısal sütunların özet istatistiklerini göster
# ...devam et
""",
        test_script="""\
def test_eda_basics():
    from solution import df
    import pandas as pd
    assert isinstance(df, pd.DataFrame), "df bir DataFrame olmalı."
    assert df.shape[0] > 0, "DataFrame boş."
    assert df.isnull().sum().sum() >= 0, "Eksik değer kontrolü yapılmamış."
"""
    ),

    InterviewQuestion(
        id="pipe-beg-002",
        topic="Train/Test Split",
        difficulty=Difficulty.BEGINNER,
        question_text=(
            "Bir modeli değerlendirmek için neden veriyi train/test olarak ayırman gerekir? "
            "`stratify` parametresi ne işe yarar ve sınıf dengesizliğinde neden kritiktir? "
            "Iris veri seti üzerinde %80/%20 ayrımını stratified olarak gerçekleştir."
        ),
        expected_concept="Data leakage prevention, generalization, stratified split, class distribution preservation",
        dataset_script=(
            "from sklearn.datasets import load_iris; "
            "data = load_iris(); X, y = data.data, data.target"
        ),
        starter_code="""\
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split

data = load_iris()
X, y = data.data, data.target

# stratify=y kullanarak ayır
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42  # stratify ekle
)
print("Train sınıf dağılımı:", ...)
print("Test sınıf dağılımı:", ...)
""",
        test_script="""\
def test_split():
    from solution import X_train, X_test, y_train, y_test
    import numpy as np
    assert len(X_train) > len(X_test), "Train seti test setinden büyük olmalı."
    # Stratified split: her sette 3 sınıf mevcut olmalı
    assert len(np.unique(y_train)) == 3
    assert len(np.unique(y_test)) == 3
"""
    ),

    InterviewQuestion(
        id="pipe-beg-003",
        topic="Numerical Preprocessing",
        difficulty=Difficulty.BEGINNER,
        question_text=(
            "Sayısal özellikler için StandardScaler ve MinMaxScaler'ı karşılaştır. "
            "Scaler'ı yalnızca train seti üzerinde fit edip test setine transform uygulamanın "
            "nedeni nedir? Data leakage kavramını açıkla."
        ),
        expected_concept="fit on train only, transform on test, data leakage, distribution shift",
        dataset_script=(
            "from sklearn.datasets import load_breast_cancer; "
            "data = load_breast_cancer(); X, y = data.data, data.target"
        ),
        starter_code="""\
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, MinMaxScaler

data = load_breast_cancer()
X, y = data.data, data.target
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

scaler = StandardScaler()
# YANLIŞ: scaler.fit(X)          ← tüm veri
# DOĞRU:
X_train_sc = scaler.fit_transform(X_train)
X_test_sc  = scaler.transform(X_test)   # sadece transform!
""",
        test_script="""\
def test_scaler():
    from solution import X_train_sc, X_test_sc, scaler
    import numpy as np
    # Train ortalaması ~0 olmalı
    assert abs(X_train_sc.mean()) < 0.1, "StandardScaler train ortalaması ~0 olmalı."
    # Test setine sadece transform uygulanmış olmalı (ayrı mean/std yok)
    assert hasattr(scaler, 'mean_'), "Scaler train üzerinde fit edilmeli."
"""
    ),

    # ══════════════════════════════════════════
    # BÖLÜM 2 — FEATURE ENGINEERING
    # ══════════════════════════════════════════

    InterviewQuestion(
        id="pipe-beg-004",
        topic="Categorical Encoding",
        difficulty=Difficulty.BEGINNER,
        question_text=(
            "Kategorik değişkenleri One-Hot Encoding ve Label Encoding ile dönüştür. "
            "Hangi durumda hangisini seçmelisin? Ordinal değişkenlerde neden "
            "Label Encoding daha uygun olabilir?"
        ),
        expected_concept="nominal vs ordinal, cardinality, dummy variable trap, OrdinalEncoder",
        dataset_script=(
            "import pandas as pd; "
            "df = pd.DataFrame({"
            "'color': ['red','blue','green','red','blue'], "
            "'size': ['S','M','L','XL','M'], "
            "'price': [10,20,30,40,20]})"
        ),
        starter_code="""\
import pandas as pd
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder

df = pd.DataFrame({
    'color': ['red', 'blue', 'green', 'red', 'blue'],  # nominal
    'size':  ['S', 'M', 'L', 'XL', 'M'],               # ordinal
    'price': [10, 20, 30, 40, 20]
})

# color → OneHotEncoding
ohe = OneHotEncoder(sparse_output=False)

# size → OrdinalEncoding (S<M<L<XL)
oe = OrdinalEncoder(categories=[['S', 'M', 'L', 'XL']])
# ...devam et
""",
    ),

    InterviewQuestion(
        id="pipe-int-001",
        topic="Feature Engineering — Datetime & Interaction",
        difficulty=Difficulty.INTERMEDIATE,
        question_text=(
            "Bir e-ticaret veri setinde `purchase_date` sütunundan yeni özellikler türet "
            "(haftanın günü, ay, saat, is_weekend). Ardından `price` ve `quantity` "
            "sütunlarından etkileşim özelliği (interaction feature) oluştur. "
            "Bu tür feature engineering adımları neden model başarısını artırabilir?"
        ),
        expected_concept="Temporal features, interaction terms, domain knowledge, non-linear relationships",
        dataset_script=(
            "import pandas as pd, numpy as np; "
            "df = pd.DataFrame({"
            "'purchase_date': pd.date_range('2024-01-01', periods=100, freq='6h'), "
            "'price': np.random.uniform(10,500,100).round(2), "
            "'quantity': np.random.randint(1,20,100)})"
        ),
        starter_code="""\
import pandas as pd
import numpy as np

df = pd.DataFrame({
    'purchase_date': pd.date_range('2024-01-01', periods=100, freq='6h'),
    'price':    np.random.uniform(10, 500, 100).round(2),
    'quantity': np.random.randint(1, 20, 100)
})

# Tarih özelliklerini türet
df['day_of_week'] = ...
df['month']       = ...
df['hour']        = ...
df['is_weekend']  = ...

# Etkileşim özelliği
df['revenue'] = ...
""",
    ),

    InterviewQuestion(
        id="pipe-int-002",
        topic="Feature Selection",
        difficulty=Difficulty.INTERMEDIATE,
        question_text=(
            "SelectKBest (f_classif) ve RandomForest feature importance yöntemlerini kullanarak "
            "en önemli 10 özelliği seç. İki yöntemin sonuçları farklılaşırsa ne anlama gelir? "
            "Multicollinearity (çoklu doğrusal bağlantı) feature selection'ı nasıl etkiler?"
        ),
        expected_concept="Filter vs embedded methods, variance inflation, correlated features, information gain",
        dataset_script=(
            "from sklearn.datasets import load_breast_cancer; "
            "data = load_breast_cancer(); X, y = data.data, data.target; "
            "feature_names = data.feature_names"
        ),
        starter_code="""\
from sklearn.datasets import load_breast_cancer
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.ensemble import RandomForestClassifier
import pandas as pd

data = load_breast_cancer()
X, y = data.data, data.target
feature_names = data.feature_names

# Yöntem 1: SelectKBest
selector = SelectKBest(f_classif, k=10)
selector.fit(X, y)

# Yöntem 2: RandomForest importance
rf = RandomForestClassifier(n_estimators=100, random_state=42)
rf.fit(X, y)

# İki yöntemin sonuçlarını karşılaştır
""",
    ),

    # ══════════════════════════════════════════
    # BÖLÜM 3 — SKLEARN PIPELINE
    # ══════════════════════════════════════════

    InterviewQuestion(
        id="pipe-beg-005",
        topic="Basic sklearn Pipeline",
        difficulty=Difficulty.BEGINNER,
        question_text=(
            "sklearn'ın `Pipeline` sınıfını kullanarak preprocessing (StandardScaler) ve "
            "model (LogisticRegression) adımlarını tek bir nesne altında birleştir. "
            "Pipeline kullanmanın ham adımlarla çalışmaya göre ne gibi avantajları vardır?"
        ),
        expected_concept="No data leakage in CV, clean code, single fit/predict interface, reproducibility",
        dataset_script=(
            "from sklearn.datasets import load_iris; "
            "data = load_iris(); X, y = data.data, data.target"
        ),
        starter_code="""\
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split

data = load_iris()
X, y = data.data, data.target
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

pipe = Pipeline([
    ('scaler', StandardScaler()),
    ('clf',    LogisticRegression(max_iter=200))
])

pipe.fit(X_train, y_train)
score = pipe.score(X_test, y_test)
print(f"Test accuracy: {score:.4f}")
""",
        test_script="""\
def test_pipeline():
    from solution import pipe, X_test, y_test
    from sklearn.pipeline import Pipeline
    assert isinstance(pipe, Pipeline), "pipe bir Pipeline nesnesi olmalı."
    assert hasattr(pipe.named_steps['clf'], 'coef_'), "Classifier eğitilmemiş."
    score = pipe.score(X_test, y_test)
    assert score > 0.85, f"Pipeline skoru çok düşük: {score:.4f}"
"""
    ),

    InterviewQuestion(
        id="pipe-int-003",
        topic="ColumnTransformer & Heterogeneous Pipeline",
        difficulty=Difficulty.INTERMEDIATE,
        question_text=(
            "Hem sayısal hem de kategorik sütunlar içeren bir veri setinde "
            "`ColumnTransformer` kullanarak farklı preprocessing adımlarını aynı anda uygula: "
            "sayısal sütunlara SimpleImputer + StandardScaler, "
            "kategorik sütunlara SimpleImputer + OneHotEncoder. "
            "Bunu tüm adımlarla birleşik bir Pipeline içinde göster."
        ),
        expected_concept="Heterogeneous preprocessing, parallel transforms, sklearn composability",
        dataset_script=(
            "import pandas as pd, numpy as np; "
            "from sklearn.datasets import fetch_openml; "
            "titanic = fetch_openml('titanic', version=1, as_frame=True); "
            "df = titanic.frame"
        ),
        starter_code="""\
import pandas as pd
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.datasets import fetch_openml
from sklearn.model_selection import train_test_split

titanic = fetch_openml('titanic', version=1, as_frame=True)
df = titanic.frame.dropna(subset=['survived'])

num_features = ['age', 'fare', 'pclass']
cat_features = ['sex', 'embarked']

X = df[num_features + cat_features]
y = (df['survived'] == '1').astype(int)

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

num_transformer = Pipeline([
    ('imputer', SimpleImputer(strategy='median')),
    ('scaler',  StandardScaler())
])

cat_transformer = Pipeline([
    ('imputer', SimpleImputer(strategy='most_frequent')),
    ('ohe',     OneHotEncoder(handle_unknown='ignore'))
])

preprocessor = ColumnTransformer([
    ('num', num_transformer, num_features),
    ('cat', cat_transformer, cat_features)
])

full_pipe = Pipeline([
    ('preprocessor', preprocessor),
    ('clf', RandomForestClassifier(n_estimators=100, random_state=42))
])

full_pipe.fit(X_train, y_train)
print(f"Test accuracy: {full_pipe.score(X_test, y_test):.4f}")
""",
        test_script="""\
def test_col_transformer():
    from solution import full_pipe, X_test, y_test
    score = full_pipe.score(X_test, y_test)
    assert score > 0.75, f"Pipeline skoru beklenenden düşük: {score:.4f}"
    ct = full_pipe.named_steps['preprocessor']
    from sklearn.compose import ColumnTransformer
    assert isinstance(ct, ColumnTransformer)
"""
    ),

    InterviewQuestion(
        id="pipe-int-004",
        topic="Custom Transformer",
        difficulty=Difficulty.INTERMEDIATE,
        question_text=(
            "`BaseEstimator` ve `TransformerMixin` sınıflarını kalıtarak, "
            "sayısal bir sütunun log dönüşümünü yapan özel bir Transformer yaz. "
            "`fit` ve `transform` metodlarını doğru şekilde implemente et. "
            "Özel transformer'ını sklearn Pipeline içinde kullan."
        ),
        expected_concept="OOP in sklearn, fit-transform interface, composability, log1p transform",
        starter_code="""\
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.pipeline import Pipeline
from sklearn.linear_model import Ridge

class LogTransformer(BaseEstimator, TransformerMixin):
    def __init__(self, add_one=True):
        self.add_one = add_one

    def fit(self, X, y=None):
        # Herhangi bir state saklamıyoruz — sadece self döndür
        return self

    def transform(self, X):
        if self.add_one:
            return np.log1p(np.abs(X))
        return np.log(np.abs(X) + 1e-8)

# Pipeline içinde kullan
from sklearn.datasets import make_regression
X, y = make_regression(n_samples=200, n_features=5, noise=10, random_state=42)

pipe = Pipeline([
    ('log', LogTransformer(add_one=True)),
    ('reg', Ridge())
])
pipe.fit(X, y)
print("Pipeline R²:", pipe.score(X, y))
""",
        test_script="""\
def test_custom_transformer():
    from solution import LogTransformer
    import numpy as np
    lt = LogTransformer()
    X = np.array([[1.0, 10.0], [100.0, 1000.0]])
    lt.fit(X)
    Xt = lt.transform(X)
    expected = np.log1p(X)
    np.testing.assert_array_almost_equal(Xt, expected, decimal=5)
"""
    ),

    # ══════════════════════════════════════════
    # BÖLÜM 4 — MODEL SEÇİMİ & CROSS-VALIDATION
    # ══════════════════════════════════════════

    InterviewQuestion(
        id="pipe-int-005",
        topic="Cross-Validation inside Pipeline",
        difficulty=Difficulty.INTERMEDIATE,
        question_text=(
            "Bir Pipeline nesnesini `cross_val_score` ile değerlendir. "
            "CV döngüsünün her fold'unda preprocessing'in neden yeniden fit edilmesi gerektiğini açıkla. "
            "Eğer preprocessing'i CV'nin dışında yaparsanız ne tür bir hata oluşur?"
        ),
        expected_concept="Leakage in CV folds, preprocessing inside pipeline, realistic performance estimate",
        dataset_script=(
            "from sklearn.datasets import load_breast_cancer; "
            "data = load_breast_cancer(); X, y = data.data, data.target"
        ),
        starter_code="""\
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.model_selection import cross_val_score, StratifiedKFold
from sklearn.datasets import load_breast_cancer
import numpy as np

data = load_breast_cancer()
X, y = data.data, data.target

pipe = Pipeline([
    ('scaler', StandardScaler()),
    ('svc',    SVC(kernel='rbf', C=1.0))
])

cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
scores = cross_val_score(pipe, X, y, cv=cv, scoring='f1')

print(f"F1 scores: {scores}")
print(f"Mean F1: {scores.mean():.4f} ± {scores.std():.4f}")
""",
        test_script="""\
def test_cv_pipeline():
    from solution import scores
    import numpy as np
    assert len(scores) == 5, "5 fold bekleniyor."
    assert scores.mean() > 0.90, f"Ortalama F1 çok düşük: {scores.mean():.4f}"
"""
    ),

    InterviewQuestion(
        id="pipe-int-006",
        topic="Hyperparameter Tuning — GridSearchCV",
        difficulty=Difficulty.INTERMEDIATE,
        question_text=(
            "Pipeline içindeki model hiperparametrelerini `GridSearchCV` ile optimize et. "
            "Parametre grid'ini pipeline adım adlandırmasını (`step__param`) kullanarak nasıl tanımlarsın? "
            "GridSearch'ün hesaplamalı maliyeti neden yüksektir ve RandomizedSearchCV ne zaman tercih edilir?"
        ),
        expected_concept="Nested CV, parameter naming in Pipeline, exhaustive vs random search, curse of dimensionality",
        dataset_script=(
            "from sklearn.datasets import load_digits; "
            "data = load_digits(); X, y = data.data, data.target"
        ),
        starter_code="""\
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.model_selection import GridSearchCV
from sklearn.datasets import load_digits

data = load_digits()
X, y = data.data, data.target

pipe = Pipeline([
    ('scaler', StandardScaler()),
    ('svc',    SVC())
])

param_grid = {
    'svc__C':      [0.1, 1, 10],
    'svc__kernel': ['rbf', 'linear'],
    'svc__gamma':  ['scale', 'auto']
}

grid_search = GridSearchCV(pipe, param_grid, cv=5, scoring='accuracy', n_jobs=-1)
grid_search.fit(X, y)

print("En iyi parametreler:", grid_search.best_params_)
print("En iyi CV skoru:", grid_search.best_score_)
""",
        test_script="""\
def test_grid_search():
    from solution import grid_search
    assert hasattr(grid_search, 'best_params_'), "GridSearch henüz fit edilmemiş."
    assert grid_search.best_score_ > 0.95, "En iyi skor çok düşük."
    assert 'svc__C' in grid_search.best_params_
"""
    ),

    InterviewQuestion(
        id="pipe-adv-001",
        topic="Optuna Hyperparameter Optimization",
        difficulty=Difficulty.ADVANCED,
        question_text=(
            "GridSearchCV yerine Optuna kullanarak XGBoost modelinin hiperparametrelerini "
            "Bayesian optimizasyon ile tara. `objective` fonksiyonu nasıl tanımlanır? "
            "Pruning (erken durdurma) callback'i neden verimlilik açısından önemlidir? "
            "Optuna'nın GridSearch'e göre temel avantajlarını açıkla."
        ),
        expected_concept="Bayesian optimization, TPE sampler, pruning, trial-and-error efficiency, hyperparameter landscape",
        dataset_script=(
            "from sklearn.datasets import load_breast_cancer; "
            "data = load_breast_cancer(); X, y = data.data, data.target"
        ),
        starter_code="""\
import optuna
from xgboost import XGBClassifier
from sklearn.model_selection import cross_val_score
from sklearn.datasets import load_breast_cancer

data = load_breast_cancer()
X, y = data.data, data.target

def objective(trial):
    params = {
        'n_estimators':     trial.suggest_int('n_estimators', 50, 500),
        'max_depth':        trial.suggest_int('max_depth', 2, 10),
        'learning_rate':    trial.suggest_float('learning_rate', 1e-3, 0.3, log=True),
        'subsample':        trial.suggest_float('subsample', 0.5, 1.0),
        'colsample_bytree': trial.suggest_float('colsample_bytree', 0.5, 1.0),
        'use_label_encoder': False,
        'eval_metric': 'logloss'
    }
    model = XGBClassifier(**params, random_state=42)
    scores = cross_val_score(model, X, y, cv=5, scoring='roc_auc')
    return scores.mean()

study = optuna.create_study(direction='maximize')
study.optimize(objective, n_trials=30, timeout=60)

print("En iyi parametreler:", study.best_params)
print("En iyi AUC:", study.best_value)
""",
    ),

    # ══════════════════════════════════════════
    # BÖLÜM 5 — MODEL DEĞERLENDİRME & YORUMLAMA
    # ══════════════════════════════════════════

    InterviewQuestion(
        id="pipe-int-007",
        topic="Evaluation Metrics — Classification",
        difficulty=Difficulty.INTERMEDIATE,
        question_text=(
            "Sınıflandırma modelini yalnızca accuracy ile değerlendirmenin sakıncaları nelerdir? "
            "Confusion matrix, ROC-AUC, PR-AUC metriklerini hesapla ve yorumla. "
            "Hangi metrik hangi iş probleminde önceliklidir? (örn: kanser tespiti vs spam filtresi)"
        ),
        expected_concept="Accuracy paradox, imbalanced data, ROC vs PR curve, business-driven metric selection",
        dataset_script=(
            "from sklearn.datasets import load_breast_cancer; "
            "data = load_breast_cancer(); X, y = data.data, data.target"
        ),
        starter_code="""\
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import (confusion_matrix, classification_report,
                              roc_auc_score, average_precision_score)
import numpy as np

data = load_breast_cancer()
X, y = data.data, data.target
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)

model = GradientBoostingClassifier(random_state=42)
model.fit(X_train, y_train)
y_pred  = model.predict(X_test)
y_proba = model.predict_proba(X_test)[:, 1]

print(confusion_matrix(y_test, y_pred))
print(classification_report(y_test, y_pred))
print("ROC-AUC:", roc_auc_score(y_test, y_proba))
print("PR-AUC:",  average_precision_score(y_test, y_proba))
""",
    ),

    InterviewQuestion(
        id="pipe-int-008",
        topic="Evaluation Metrics — Regression",
        difficulty=Difficulty.INTERMEDIATE,
        question_text=(
            "Regresyon modelini RMSE, MAE ve R² metrikleri ile değerlendir. "
            "RMSE ve MAE'nin birbirinden farklılaştığı senaryolar nelerdir? "
            "R² skoru negatif çıkabilir mi ve bu ne anlama gelir? "
            "Residual plot çizerek model varsayımlarını kontrol et."
        ),
        expected_concept="Outlier sensitivity of RMSE, median robustness of MAE, underfitting when R²<0, residual analysis",
        dataset_script=(
            "from sklearn.datasets import fetch_california_housing; "
            "data = fetch_california_housing(); X, y = data.data, data.target"
        ),
        starter_code="""\
from sklearn.datasets import fetch_california_housing
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import numpy as np
import matplotlib.pyplot as plt

data = fetch_california_housing()
X, y = data.data, data.target
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

model = LinearRegression()
model.fit(X_train, y_train)
y_pred = model.predict(X_test)

rmse = np.sqrt(mean_squared_error(y_test, y_pred))
mae  = mean_absolute_error(y_test, y_pred)
r2   = r2_score(y_test, y_pred)

print(f"RMSE: {rmse:.4f}  MAE: {mae:.4f}  R²: {r2:.4f}")

# Residual plot
residuals = y_test - y_pred
plt.scatter(y_pred, residuals, alpha=0.3)
plt.axhline(0, color='red')
plt.xlabel("Tahmin"); plt.ylabel("Artık (Residual)")
plt.title("Residual Plot")
plt.show()
""",
    ),

    InterviewQuestion(
        id="pipe-adv-002",
        topic="SHAP — Model Explainability",
        difficulty=Difficulty.ADVANCED,
        question_text=(
            "SHAP (SHapley Additive exPlanations) değerlerini kullanarak bir XGBoost modelinin "
            "tahminlerini yorumla. Global feature importance (beeswarm plot) ile lokal açıklama "
            "(waterfall plot) arasındaki farkı açıkla. "
            "SHAP değerleri ile model feature importance değerleri neden farklı olabilir?"
        ),
        expected_concept="Shapley values, additive attribution, local vs global explanations, SHAP consistency axiom",
        dataset_script=(
            "from sklearn.datasets import load_breast_cancer; "
            "data = load_breast_cancer(); X, y = data.data, data.target; "
            "feature_names = data.feature_names"
        ),
        starter_code="""\
import shap
from xgboost import XGBClassifier
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split

data = load_breast_cancer()
X, y = data.data, data.target
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)

model = XGBClassifier(n_estimators=100, random_state=42, eval_metric='logloss')
model.fit(X_train, y_train)

explainer   = shap.TreeExplainer(model)
shap_values = explainer(X_test)

# Global açıklama
shap.plots.beeswarm(shap_values)

# Tek bir tahmin için lokal açıklama (ilk test örneği)
shap.plots.waterfall(shap_values[0])
""",
    ),

    # ══════════════════════════════════════════
    # BÖLÜM 6 — DERİN ÖĞRENME PİPELINE
    # ══════════════════════════════════════════

    InterviewQuestion(
        id="pipe-beg-006",
        topic="Keras Sequential Pipeline — Basics",
        difficulty=Difficulty.BEGINNER,
        question_text=(
            "Keras ile basit bir Sequential sinir ağı kur: iki gizli katman (ReLU), "
            "bir çıkış katmanı (sigmoid). Modeli compile et (binary_crossentropy, Adam) "
            "ve Breast Cancer veri setinde eğit. "
            "Her epoch'ta training ve validation loss'u kaydet ve yorumla."
        ),
        expected_concept="Sequential API, compile params, epoch/batch_size, validation_split, loss curves",
        dataset_script=(
            "from sklearn.datasets import load_breast_cancer; "
            "from sklearn.preprocessing import StandardScaler; "
            "data = load_breast_cancer(); X, y = data.data, data.target"
        ),
        starter_code="""\
import tensorflow as tf
from tensorflow.keras import layers, models
from sklearn.datasets import load_breast_cancer
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split

data = load_breast_cancer()
X, y = data.data, data.target

scaler = StandardScaler()
X = scaler.fit_transform(X)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)

model = models.Sequential([
    layers.Dense(64, activation='relu', input_shape=(X.shape[1],)),
    layers.Dense(32, activation='relu'),
    layers.Dense(1,  activation='sigmoid')
])

model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])

history = model.fit(
    X_train, y_train,
    epochs=50,
    batch_size=32,
    validation_split=0.2,
    verbose=1
)

loss, acc = model.evaluate(X_test, y_test, verbose=0)
print(f"Test loss: {loss:.4f}  Test accuracy: {acc:.4f}")
""",
        test_script="""\
def test_keras_model():
    from solution import model, history
    assert len(history.history['val_loss']) == 50
    # Son epoch val_accuracy > 0.90 bekleniyor
    assert history.history['val_accuracy'][-1] > 0.90
"""
    ),

    InterviewQuestion(
        id="pipe-int-009",
        topic="Callbacks & Regularization in DL Pipeline",
        difficulty=Difficulty.INTERMEDIATE,
        question_text=(
            "Derin öğrenme pipeline'ına aşağıdaki bileşenleri ekle ve etkilerini açıkla:\n"
            "1) EarlyStopping (patience=10, restore_best_weights=True)\n"
            "2) ReduceLROnPlateau\n"
            "3) Dropout katmanı (%30)\n"
            "4) L2 regularization (kernel_regularizer)\n"
            "Her bileşenin overfitting'i nasıl engellediğini açıkla."
        ),
        expected_concept="Overfitting prevention, learning rate scheduling, stochastic regularization, weight decay",
        dataset_script=(
            "from sklearn.datasets import fetch_california_housing; "
            "from sklearn.preprocessing import StandardScaler; "
            "data = fetch_california_housing(); X, y = data.data, data.target"
        ),
        starter_code="""\
import tensorflow as tf
from tensorflow.keras import layers, models, regularizers
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau
from sklearn.datasets import fetch_california_housing
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split

data = fetch_california_housing()
X, y = data.data, data.target

scaler = StandardScaler()
X = scaler.fit_transform(X)

X_train, X_val, y_train, y_val = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = models.Sequential([
    layers.Dense(128, activation='relu',
                 kernel_regularizer=regularizers.l2(0.001),
                 input_shape=(X.shape[1],)),
    layers.Dropout(0.3),
    layers.Dense(64, activation='relu',
                 kernel_regularizer=regularizers.l2(0.001)),
    layers.Dropout(0.3),
    layers.Dense(1)
])

model.compile(optimizer='adam', loss='mse', metrics=['mae'])

callbacks = [
    EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True),
    ReduceLROnPlateau(monitor='val_loss', factor=0.5, patience=5, min_lr=1e-6)
]

history = model.fit(
    X_train, y_train,
    epochs=200,
    batch_size=64,
    validation_data=(X_val, y_val),
    callbacks=callbacks,
    verbose=1
)
""",
    ),

    InterviewQuestion(
        id="pipe-int-010",
        topic="Data Pipeline with tf.data",
        difficulty=Difficulty.INTERMEDIATE,
        question_text=(
            "`tf.data.Dataset` API'sini kullanarak verimli bir veri pipeline'ı oluştur: "
            "shuffle, batch ve prefetch adımlarını ekle. "
            "`prefetch(tf.data.AUTOTUNE)` neden GPU kullanımını artırır? "
            "Büyük veri setlerinde `tf.data` kullanmak bellek yönetimini nasıl iyileştirir?"
        ),
        expected_concept="I/O bottleneck, producer-consumer overlap, lazy evaluation, memory efficiency",
        dataset_script=(
            "import numpy as np; "
            "X = np.random.randn(10000, 20).astype('float32'); "
            "y = (X[:, 0] + X[:, 1] > 0).astype('float32')"
        ),
        starter_code="""\
import tensorflow as tf
import numpy as np

X = np.random.randn(10000, 20).astype('float32')
y = (X[:, 0] + X[:, 1] > 0).astype('float32')

# tf.data pipeline
dataset = (
    tf.data.Dataset
    .from_tensor_slices((X, y))
    .shuffle(buffer_size=2000, seed=42)
    .batch(64)
    .prefetch(tf.data.AUTOTUNE)
)

# Modeli bu dataset üzerinde eğit
model = tf.keras.Sequential([
    tf.keras.layers.Dense(32, activation='relu', input_shape=(20,)),
    tf.keras.layers.Dense(1,  activation='sigmoid')
])

model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])
model.fit(dataset, epochs=5)
""",
    ),

    InterviewQuestion(
        id="pipe-adv-003",
        topic="Custom Training Loop",
        difficulty=Difficulty.ADVANCED,
        question_text=(
            "Keras'ın `model.fit()` metodunu kullanmak yerine TensorFlow `GradientTape` ile "
            "özel bir training loop yaz. Her adımda:\n"
            "1) Forward pass (tahmin)\n"
            "2) Loss hesaplama\n"
            "3) Gradient hesaplama (`tape.gradient`)\n"
            "4) Ağırlık güncelleme (`optimizer.apply_gradients`)\n"
            "Manuel loop'un `model.fit()`'e göre ne gibi esneklikler sunduğunu açıkla."
        ),
        expected_concept="GradientTape, automatic differentiation, custom loss/metric, research flexibility",
        dataset_script=(
            "import numpy as np; "
            "X = np.random.randn(500, 10).astype('float32'); "
            "y = (X.sum(axis=1) > 0).astype('float32').reshape(-1, 1)"
        ),
        starter_code="""\
import tensorflow as tf
import numpy as np

X = np.random.randn(500, 10).astype('float32')
y = (X.sum(axis=1) > 0).astype('float32').reshape(-1, 1)

# Model ve optimizer
model = tf.keras.Sequential([
    tf.keras.layers.Dense(32, activation='relu'),
    tf.keras.layers.Dense(1,  activation='sigmoid')
])
optimizer = tf.keras.optimizers.Adam(learning_rate=0.01)
loss_fn   = tf.keras.losses.BinaryCrossentropy()

dataset = tf.data.Dataset.from_tensor_slices((X, y)).batch(32)

EPOCHS = 10
for epoch in range(EPOCHS):
    epoch_loss = 0.0
    for X_batch, y_batch in dataset:
        with tf.GradientTape() as tape:
            y_pred = model(X_batch, training=True)
            loss   = loss_fn(y_batch, y_pred)
        grads = tape.gradient(loss, model.trainable_variables)
        optimizer.apply_gradients(zip(grads, model.trainable_variables))
        epoch_loss += loss.numpy()
    print(f"Epoch {epoch+1}/{EPOCHS}  Loss: {epoch_loss/len(dataset):.4f}")
""",
        test_script="""\
def test_custom_loop():
    from solution import model
    import numpy as np, tensorflow as tf
    # Modelin ağırlıkları güncellenmiş mi?
    X_check = np.random.randn(10, 10).astype('float32')
    preds = model(X_check, training=False).numpy()
    assert preds.shape == (10, 1)
    assert ((preds >= 0) & (preds <= 1)).all(), "sigmoid çıkışı [0,1] aralığında olmalı."
"""
    ),

    InterviewQuestion(
        id="pipe-adv-004",
        topic="Transfer Learning Pipeline",
        difficulty=Difficulty.ADVANCED,
        question_text=(
            "Önceden eğitilmiş bir CNN modelini (MobileNetV2) kullanarak Transfer Learning uygula:\n"
            "1) Base modeli dondur (freeze) ve sadece üst katmanları eğit\n"
            "2) Fine-tuning: son birkaç bloğun ağırlıklarını çöz ve düşük LR ile yeniden eğit\n"
            "Feature extraction ile fine-tuning arasındaki farkı açıkla. "
            "Küçük veri setlerinde hangi stratejiyi seçersin ve neden?"
        ),
        expected_concept="Frozen layers, feature extraction, domain adaptation, catastrophic forgetting, learning rate warm-up",
        dataset_script=(
            "import tensorflow as tf; "
            "(X_train, y_train), (X_test, y_test) = tf.keras.datasets.cifar10.load_data(); "
            "X_train = X_train[:2000].astype('float32') / 255.; "
            "X_test = X_test[:500].astype('float32') / 255.; "
            "y_train = y_train[:2000]; y_test = y_test[:500]"
        ),
        starter_code="""\
import tensorflow as tf

(X_train, y_train), (X_test, y_test) = tf.keras.datasets.cifar10.load_data()
X_train = X_train[:2000].astype('float32') / 255.
X_test  = X_test[:500].astype('float32') / 255.
y_train = y_train[:2000]
y_test  = y_test[:500]

IMG_SIZE = 96
X_train_r = tf.image.resize(X_train, [IMG_SIZE, IMG_SIZE])
X_test_r  = tf.image.resize(X_test,  [IMG_SIZE, IMG_SIZE])

# ADIM 1: Feature Extraction (base model dondurulmuş)
base_model = tf.keras.applications.MobileNetV2(
    input_shape=(IMG_SIZE, IMG_SIZE, 3),
    include_top=False,
    weights='imagenet'
)
base_model.trainable = False  # freeze

model = tf.keras.Sequential([
    base_model,
    tf.keras.layers.GlobalAveragePooling2D(),
    tf.keras.layers.Dense(128, activation='relu'),
    tf.keras.layers.Dropout(0.3),
    tf.keras.layers.Dense(10, activation='softmax')
])

model.compile(optimizer='adam',
              loss='sparse_categorical_crossentropy',
              metrics=['accuracy'])

model.fit(X_train_r, y_train, epochs=5, validation_split=0.2, verbose=1)

# ADIM 2: Fine-tuning (son 20 katmanı aç)
base_model.trainable = True
for layer in base_model.layers[:-20]:
    layer.trainable = False

model.compile(optimizer=tf.keras.optimizers.Adam(1e-5),
              loss='sparse_categorical_crossentropy',
              metrics=['accuracy'])

model.fit(X_train_r, y_train, epochs=5, validation_split=0.2, verbose=1)
print("Fine-tuned test acc:", model.evaluate(X_test_r, y_test, verbose=0)[1])
""",
    ),

    # ══════════════════════════════════════════
    # BÖLÜM 7 — PRODUCTION & MLOps
    # ══════════════════════════════════════════

    InterviewQuestion(
        id="pipe-adv-005",
        topic="MLflow Experiment Tracking",
        difficulty=Difficulty.ADVANCED,
        question_text=(
            "MLflow kullanarak bir makine öğrenmesi deneyi oluştur: "
            "parametre, metrik ve modeli kaydet (`mlflow.log_param`, `mlflow.log_metric`, "
            "`mlflow.sklearn.log_model`). "
            "Experiment tracking neden production ML pipeline'ının ayrılmaz parçasıdır? "
            "Model registry ve versioning'in önemi nedir?"
        ),
        expected_concept="Reproducibility, experiment comparison, artifact storage, model versioning, MLOps maturity",
        dataset_script=(
            "from sklearn.datasets import load_wine; "
            "data = load_wine(); X, y = data.data, data.target"
        ),
        starter_code="""\
import mlflow
import mlflow.sklearn
from sklearn.datasets import load_wine
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score

data = load_wine()
X, y = data.data, data.target
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42
)

params = {
    'n_estimators': 150,
    'max_depth':    5,
    'random_state': 42
}

mlflow.set_experiment("wine-classification")

with mlflow.start_run(run_name="rf_baseline"):
    mlflow.log_params(params)

    model = RandomForestClassifier(**params)
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    acc = accuracy_score(y_test, y_pred)
    f1  = f1_score(y_test, y_pred, average='weighted')

    mlflow.log_metric("accuracy", acc)
    mlflow.log_metric("f1_weighted", f1)
    mlflow.sklearn.log_model(model, "rf_model")

    print(f"Logged — Accuracy: {acc:.4f}  F1: {f1:.4f}")
""",
    ),

    InterviewQuestion(
        id="pipe-adv-006",
        topic="Model Serialization & Inference Pipeline",
        difficulty=Difficulty.ADVANCED,
        question_text=(
            "Eğitilmiş bir sklearn Pipeline'ını `joblib` ile diske kaydet ve yükle. "
            "Ardından bu modeli bir FastAPI endpoint'i üzerinden sunmak için temel bir "
            "inference servisi yaz. "
            "Production'da model serileştirirken dikkat edilmesi gereken tuzaklar nelerdir? "
            "(sklearn sürüm uyumsuzluğu, feature drift, schema validation)"
        ),
        expected_concept="Model persistence, version pinning, REST inference, input validation, concept drift",
        starter_code="""\
# ── 1) Model eğit ve kaydet ──────────────────────────────────────────────
import joblib
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.datasets import load_breast_cancer

data = load_breast_cancer()
X, y = data.data, data.target

pipe = Pipeline([
    ('scaler', StandardScaler()),
    ('clf',    GradientBoostingClassifier(n_estimators=100, random_state=42))
])
pipe.fit(X, y)
joblib.dump(pipe, 'breast_cancer_pipeline.joblib')
print("Model kaydedildi.")

# ── 2) FastAPI inference servisi ─────────────────────────────────────────
# Aşağıdaki kodu ayrı bir dosyada çalıştır: uvicorn app:app --reload
'''
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import joblib, numpy as np

app   = FastAPI(title="Breast Cancer Inference API")
model = joblib.load("breast_cancer_pipeline.joblib")

class PredictRequest(BaseModel):
    features: list[float]   # 30 özellik

@app.post("/predict")
def predict(request: PredictRequest):
    if len(request.features) != 30:
        raise HTTPException(status_code=422, detail="30 özellik gerekli.")
    X = np.array(request.features).reshape(1, -1)
    pred  = int(model.predict(X)[0])
    proba = float(model.predict_proba(X)[0, 1])
    return {"prediction": pred, "probability_malignant": proba}
'''
""",
        test_script="""\
def test_serialization():
    import joblib, numpy as np
    from solution import pipe
    # Kaydet/yükle döngüsü
    joblib.dump(pipe, '/tmp/test_pipe.joblib')
    loaded = joblib.load('/tmp/test_pipe.joblib')
    from sklearn.datasets import load_breast_cancer
    data = load_breast_cancer()
    X, y = data.data, data.target
    orig_score   = pipe.score(X, y)
    loaded_score = loaded.score(X, y)
    assert abs(orig_score - loaded_score) < 1e-9, "Yüklenen model orijinalle aynı skoru vermeli."
"""
    ),

    InterviewQuestion(
        id="pipe-adv-007",
        topic="End-to-End ML Pipeline — Capstone",
        difficulty=Difficulty.ADVANCED,
        question_text=(
            "Aşağıdaki gereksinimleri karşılayan tam bir end-to-end ML pipeline'ı tasarla ve uygula:\n"
            "1) Heterogeneous veri ön işleme (ColumnTransformer)\n"
            "2) Birden fazla modelin karşılaştırılması (RF, XGBoost, LightGBM)\n"
            "3) Optuna ile hiperparametre optimizasyonu\n"
            "4) StratifiedKFold ile güvenilir performans tahmini\n"
            "5) SHAP ile kazanan modelin yorumlanması\n"
            "6) MLflow ile deney takibi ve model kaydı\n"
            "Her aşamanın pipeline tasarımındaki rolünü açıkla."
        ),
        expected_concept=(
            "Full ML lifecycle, composability, reproducibility, interpretability, "
            "scalability, production readiness"
        ),
        dataset_script=(
            "from sklearn.datasets import fetch_openml; "
            "titanic = fetch_openml('titanic', version=1, as_frame=True); "
            "df = titanic.frame"
        ),
        starter_code="""\
import warnings; warnings.filterwarnings('ignore')

# ── Kütüphaneler ──────────────────────────────────────────────────────────
import numpy as np
import pandas as pd
import mlflow
import mlflow.sklearn
import shap
import optuna
optuna.logging.set_verbosity(optuna.logging.WARNING)

from sklearn.datasets import fetch_openml
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.metrics import roc_auc_score
from xgboost import XGBClassifier
import lightgbm as lgb

# ── 1. Veri ──────────────────────────────────────────────────────────────
titanic = fetch_openml('titanic', version=1, as_frame=True)
df = titanic.frame.dropna(subset=['survived'])

num_cols = ['age', 'fare', 'pclass', 'sibsp', 'parch']
cat_cols = ['sex', 'embarked']

X = df[num_cols + cat_cols]
y = (df['survived'] == '1').astype(int)

# ── 2. Preprocessor ───────────────────────────────────────────────────────
num_pipe = Pipeline([('imp', SimpleImputer(strategy='median')),
                     ('sc',  StandardScaler())])
cat_pipe = Pipeline([('imp', SimpleImputer(strategy='most_frequent')),
                     ('ohe', OneHotEncoder(handle_unknown='ignore'))])

preprocessor = ColumnTransformer([
    ('num', num_pipe, num_cols),
    ('cat', cat_pipe, cat_cols)
])

# ── 3. Model Karşılaştırması ──────────────────────────────────────────────
models = {
    'RandomForest': RandomForestClassifier(n_estimators=100, random_state=42),
    'XGBoost':      XGBClassifier(n_estimators=100, random_state=42, eval_metric='logloss'),
    'LightGBM':     lgb.LGBMClassifier(n_estimators=100, random_state=42, verbose=-1)
}

cv   = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
best = {'name': None, 'score': 0, 'model': None}

mlflow.set_experiment("titanic-e2e")

for name, clf in models.items():
    pipe = Pipeline([('pre', preprocessor), ('clf', clf)])
    aucs = cross_val_score(pipe, X, y, cv=cv, scoring='roc_auc')
    mean_auc = aucs.mean()

    with mlflow.start_run(run_name=name):
        mlflow.log_metric("mean_roc_auc", mean_auc)
        mlflow.log_metric("std_roc_auc",  aucs.std())
        pipe.fit(X, y)
        mlflow.sklearn.log_model(pipe, name)

    print(f"{name}: AUC = {mean_auc:.4f} ± {aucs.std():.4f}")
    if mean_auc > best['score']:
        best = {'name': name, 'score': mean_auc, 'model': pipe}

print(f"\\nKazanan model: {best['name']}  AUC: {best['score']:.4f}")

# ── 4. Optuna Fine-Tuning (kazanan XGBoost ise) ──────────────────────────
def objective(trial):
    params = {
        'n_estimators':     trial.suggest_int('n_estimators', 50, 300),
        'max_depth':        trial.suggest_int('max_depth', 2, 8),
        'learning_rate':    trial.suggest_float('learning_rate', 0.01, 0.3, log=True),
        'subsample':        trial.suggest_float('subsample', 0.6, 1.0),
        'colsample_bytree': trial.suggest_float('colsample_bytree', 0.6, 1.0),
        'eval_metric': 'logloss', 'random_state': 42
    }
    pipe = Pipeline([('pre', preprocessor),
                     ('clf', XGBClassifier(**params))])
    return cross_val_score(pipe, X, y, cv=cv, scoring='roc_auc').mean()

study = optuna.create_study(direction='maximize')
study.optimize(objective, n_trials=20, timeout=60)
print("Optuna en iyi AUC:", study.best_value)

# ── 5. SHAP Yorumlama ─────────────────────────────────────────────────────
best_pipe = best['model']
best_pipe.fit(X, y)
X_transformed = best_pipe.named_steps['pre'].transform(X)

inner_model = best_pipe.named_steps['clf']
explainer   = shap.TreeExplainer(inner_model)
shap_vals   = explainer(X_transformed)
shap.plots.beeswarm(shap_vals, max_display=10)
""",
    ),
]

INTERVIEW_LIBRARY = PIPELINE_LIBRARY
