import torch
from catboost import CatBoostClassifier
from lightgbm import LGBMClassifier
from sklearn.datasets import load_breast_cancer
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold, train_test_split
from xgboost import XGBClassifier


def get_device():
    if torch.cuda.is_available():
        return torch.device("cuda")  # NVIDIA GPU
    if torch.backends.mps.is_available():
        return torch.device("mps")  # Apple 실리콘 GPU
    return torch.device("cpu")


device = get_device()
print(device)


X, y = load_breast_cancer(return_X_y=True)
y = 1 - y  # 1 = 악성

X_학습, X_시험, y_학습, y_시험 = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=42
)

trainX = X
trainY = y


xgb = XGBClassifier()
lgb = LGBMClassifier()
gbm = GradientBoostingClassifier()
cat = CatBoostClassifier()

lreg = LogisticRegression()
# 최적의 파라미터 값 찾아보기
from sklearn.model_selection import GridSearchCV

# XGB
param_xgb = {
    "max_depth": [10, 30, 50],
    "min_child_weight": [1, 3, 6, 10],
    "n_estimators": [200, 300, 500, 1000],
}
# LGB
param_lgb = {
    "learning_rate": [0.01, 0.1, 0.2, 0.3, 0.4, 0.5],
    "max_depth": [25, 50, 75],
    "num_leaves": [100, 300, 500, 900, 1200],
    "n_estimators": [100, 200, 300, 500, 800, 1000],
    "learning_rate": [0.01, 0.1, 0.2, 0.3, 0.4, 0.5],
}
# GBM
param_gbm = {
    "max_depth": [4, 5, 6, 7, 8, 9, 10],
    "learning_rate": [0.01, 0.1, 0.2, 0.3, 0.4, 0.5],
    "n_estimators": [100, 200, 300, 500],
}
# CAT
param_cat = {
    "depth": [6, 4, 5, 7, 8, 9, 10],
    "iterations": [250, 100, 500, 1000],
    "learning_rate": [0.001, 0.01, 0.1, 0.2, 0.3],
    "l2_leaf_reg": [2, 5, 10, 20, 30],
    "border_count": [254],
}

# Logistic
param_lreg = {"C": [1.0, 3, 5, 7, 10], "max_iter": [50, 200, 100, 300, 500, 700, 800]}
# cv = StratifiedKFold(n_splits=5, shuffle = True, random_state=42)
gscv_xgb = GridSearchCV(
    estimator=xgb,
    param_grid=param_xgb,
    scoring="accuracy",
    cv=3,
    refit=True,
    n_jobs=1,
    verbose=2,
)
gscv_lgb = GridSearchCV(
    estimator=lgb,
    param_grid=param_lgb,
    scoring="accuracy",
    cv=3,
    refit=True,
    n_jobs=1,
    verbose=2,
)
gscv_gbm = GridSearchCV(
    estimator=gbm,
    param_grid=param_gbm,
    scoring="accuracy",
    cv=3,
    refit=True,
    n_jobs=1,
    verbose=2,
)
gscv_cat = GridSearchCV(
    estimator=cat,
    param_grid=param_cat,
    scoring="accuracy",
    cv=3,
    refit=True,
    n_jobs=1,
    verbose=2,
)
gscv_lreg = GridSearchCV(
    estimator=lreg,
    param_grid=param_lreg,
    scoring="accuracy",
    cv=3,
    refit=True,
    n_jobs=1,
    verbose=2,
)
gscv_xgb.fit(trainX, trainY)
gscv_lgb.fit(trainX, trainY)
gscv_gbm.fit(trainX, trainY)
gscv_cat.fit(trainX, trainY)
gscv_lreg.fit(trainX, trainY)
print("XGB Best Params:", gscv_xgb.best_params_)
print("LGB Best Params:", gscv_lgb.best_params_)
print("GBM Best Params:", gscv_gbm.best_params_)
print("CAT Best Params:", gscv_cat.best_params_)
print("Logistic Regression Best Params:", gscv_lreg.best_params_)
