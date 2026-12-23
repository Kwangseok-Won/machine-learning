# [2권 Chapter 3. scikit-learn으로 보는 고전 머신러닝 · 3.13 실습: 캘리포니아 집값 예측 모델 고르기 · manuscript-vol2/chapters/03-classic-ml.md:1279]
import os

from sklearn.datasets import fetch_california_housing
from sklearn.dummy import DummyRegressor
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import KFold, cross_validate, train_test_split
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

# 여러 모델을 같은 교차검증 조건으로 비교한다.
# 기준선과 모델들을 공정한 조건에서 비교

# 세 파일 모두 캘리포니아 주택 데이터의 중간 주택 가격을 예측합니다. 여기서 X는 특성, y는 예측할 값
X, y = fetch_california_housing(
    data_home=os.environ.get("BOOK_DATA_DIR", "data"), return_X_y=True, as_frame=True
)
X_학습, X_시험, y_학습, y_시험 = train_test_split(X, y, test_size=0.2, random_state=42)

후보들 = {
    "평균 찍기": DummyRegressor(),  # 학습 데이터의 평균값을 예측하는 단순 기준선
    # 표준화 후 특성과 가격 사이의 선형 관계를 학습
    "선형 회귀": make_pipeline(StandardScaler(), LinearRegression()),
    # 표준화 후 가까운 데이터들의 가격을 참고
    "최근접 이웃": make_pipeline(StandardScaler(), KNeighborsRegressor(n_neighbors=10)),
    # 여러 결정 트리의 예측을 모음
    "랜덤 포레스트": RandomForestRegressor(
        n_estimators=100, min_samples_leaf=2, n_jobs=-1, random_state=0
    ),
    # 트리를 차례로 추가하며 예측을 개선
    "부스팅": HistGradientBoostingRegressor(random_state=0),
}

# 5겹 교차검증은 학습 세트를 다섯 부분으로 나누어, 매번 네 부분으로 학습하고 나머지 한 부분으로 평가합니다. 모든 후보 모델이 같은 분할을 쓰니 비교 조건이 맞춰집니다. cross_validate는 각 분할의 평가 점수를 반환하고, 여러 metric을 지정하면 test_<metric 이름> 형태의 결과를 줍니다.
접기 = KFold(n_splits=5, shuffle=True, random_state=0)
for 이름, 모델 in 후보들.items():  # 시험 세트는 여기서 쓰지 않는다
    # neg_root_mean_squared_error가 음수인 건 처음 보면 이상하지만, scikit-learn의 탐색·평가 규칙은 대체로 점수가 클수록 좋게 맞춰져 있기 때문입니다. RMSE는 작을수록 좋으므로 음수로 바꿔 반환하고, 코드에서 다시 부호를 뒤집습니다.
    결과 = cross_validate(
        모델,
        X_학습,
        y_학습,
        cv=접기,
        scoring=[
            "neg_root_mean_squared_error",
            # R²: 평균만 예측하는 기준선과 비교해 데이터 변동을 얼마나 설명하는지 나타내는 지표입니다. 1에 가까울수록 좋고, 0보다 작을 수도 있습니다.
            "r2",
        ],
    )
    # 오차를 타깃과 같은 단위로 나타냅니다. 큰 오차에 더 민감
    rmse = -결과["test_neg_root_mean_squared_error"]
    print(
        f"{이름}: RMSE {rmse.mean():.3f} ± {rmse.std():.3f}, R² {결과['test_r2'].mean():.3f}"
    )
