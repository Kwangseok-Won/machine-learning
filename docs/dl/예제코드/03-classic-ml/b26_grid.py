# [2권 Chapter 3. scikit-learn으로 보는 고전 머신러닝 · 3.10 하이퍼파라미터 탐색 · manuscript-vol2/chapters/03-classic-ml.md:1072]
import pandas as pd
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

# 먼저 데이터를 불러오고 정답 라벨을 뒤집습니다.
X, y = load_breast_cancer(return_X_y=True)
# 이 데이터셋은 원래 0 = 악성, 1 = 양성(benign) 순서라서, 1 - y를 적용하면 1 = 악성(malignant)이 됩니다.
y = 1 - y  # 1 = 악성

# test_size=0.25: 데이터의 25%를 최종 시험용으로 따로 둡니다.
# stratify=y: 학습용과 시험용에서 클래스 비율이 비슷하도록 나눕니다.
# random_state=42: 같은 코드로 실행할 때 같은 분할이 나오도록 난수 시드를 고정합니다.
X_학습, X_시험, y_학습, y_시험 = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=42
)

# 파이프라인은 표준화와 KNN 분류기를 순서대로 연결합니다. KNN은 데이터 점들 사이의 거리를 이용하므로, 값의 범위가 큰 특성이 거리 계산을 과도하게 좌우하지 않도록 표준화하는 게 중요
# 이 표준화가 파이프라인 안에 들어 있다는 점도 중요합니다. 각 교차검증 분할마다 표준화 기준은 그 분할의 학습 부분에서만 계산되고, 검증 부분에는 그 기준만 적용됩니다. 전체 데이터를 먼저 표준화해 검증 데이터 정보가 새어 들어가는 것을 막는 방식
파이프 = make_pipeline(StandardScaler(), KNeighborsClassifier())
후보 = {
    "kneighborsclassifier__n_neighbors": [1, 3, 5, 9, 15, 25],  # 단계이름__설정이름
    "kneighborsclassifier__weights": ["uniform", "distance"],
}

# scoring="f1"을 쓰면 기본적으로 양성 라벨인 1을 대상으로 F1을 계산
# 즉, 여기서는 악성을 양성 클래스로 놓고 평가합니다.
탐색 = GridSearchCV(
    파이프,
    후보,
    scoring="f1",
    cv=StratifiedKFold(n_splits=5, shuffle=True, random_state=0),
)
탐색.fit(X_학습, y_학습)  # 6 × 2 = 12조합 × 5묶음 = 60번 학습

print("가장 좋은 조합:", 탐색.best_params_)
print(f"그 조합의 교차 검증 F1: {탐색.best_score_:.3f}")
표 = pd.DataFrame(탐색.cv_results_)[
    [
        "param_kneighborsclassifier__n_neighbors",
        "param_kneighborsclassifier__weights",
        "mean_test_score",
        "rank_test_score",
    ]
]
표.columns = ["n_neighbors", "weights", "mean_f1", "rank"]
표 = 표.round(3)
print(표.sort_values("rank").head(4).to_string(index=False))
