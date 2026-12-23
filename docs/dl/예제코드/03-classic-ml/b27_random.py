# [2권 Chapter 3. scikit-learn으로 보는 고전 머신러닝 · 3.10 하이퍼파라미터 탐색 · manuscript-vol2/chapters/03-classic-ml.md:1124]
from scipy.stats import loguniform, randint
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import (
    RandomizedSearchCV,
    StratifiedKFold,
    train_test_split,
)

X, y = load_breast_cancer(return_X_y=True)
# y = 1 - y로 라벨을 뒤집어 1을 악성(malignant)​으로 둡니다.
y = 1 - y  # 1 = 악성
# 학습용/시험용 분할에서 stratify=y를 써서 두 클래스의 비율이 비슷하게 유지되도록
X_학습, X_시험, y_학습, y_시험 = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=42
)

# 이 모델은 여러 결정트리를 차례로 더해 예측을 개선하는 히스토그램 기반 그래디언트 부스팅 분류기입니다.
분포 = {
    "learning_rate": loguniform(0.01, 0.3),  # 0.01~0.3을 자릿수 기준으로 고르게
    "max_leaf_nodes": randint(4, 32),  # 4 이상 32 미만 정수
    "min_samples_leaf": randint(5, 40),
}
# 모든 조합을 훑는 대신, 지정한 분포에서 15개 조합을 뽑아 평가
# 시험 데이터는 탐색 단계에서 보지 않습니다. RandomizedSearchCV는 학습 데이터 안에서 교차검증으로 조합을 고른 뒤, 마지막에 별도로 남겨둔 시험 데이터로 평가합니다.
탐색 = RandomizedSearchCV(
    HistGradientBoostingClassifier(random_state=0),
    분포,
    n_iter=15,
    scoring="roc_auc",
    random_state=0,
    cv=StratifiedKFold(n_splits=5, shuffle=True, random_state=0),
)
탐색.fit(X_학습, y_학습)  # 15조합 × 5묶음 = 75번 학습

최고 = 탐색.best_params_
print(
    f"learning_rate={최고['learning_rate']:.4f}, max_leaf_nodes={최고['max_leaf_nodes']},"
    f" min_samples_leaf={최고['min_samples_leaf']}"
)
print(f"교차 검증 ROC-AUC: {탐색.best_score_:.4f}")
# best_estimator_는 최고 조합으로 학습 세트 전체를 다시 배운 모델
시험_점수 = roc_auc_score(y_시험, 탐색.predict_proba(X_시험)[:, 1])
print(f"시험 세트 ROC-AUC: {시험_점수:.4f}")
