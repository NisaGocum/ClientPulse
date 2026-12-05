from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score
from sklearn.metrics import precision_score
from sklearn.metrics import recall_score
from sklearn.metrics import f1_score
from sklearn.metrics import confusion_matrix
from sklearn.metrics import roc_auc_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import average_precision_score

import joblib
import os

import pandas as pd
from sklearn.model_selection import GroupShuffleSplit

df = pd.read_parquet("data/user_monthly.parquet")

# Egitim icin uygun kayitlari secme
df = df[df["churned"] == 0]
df = df[df["month"] < df["month"].max()]

features = [
    "sessions",
    "feature_usage_score",
    "support_tickets",
    "payment_failures",
    "nps_score",
    "active_seats",
    "tenure_month",
    "monthly_price"
]

X = df[features]
y = df["churned_next_month"]

groups = df["user_id"]

splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.30,
    random_state=42
)

train_idx, temp_idx = next(
    splitter.split(X, y, groups)
)

X_train = X.iloc[train_idx]
y_train = y.iloc[train_idx]

X_temp = X.iloc[temp_idx]
y_temp = y.iloc[temp_idx]

print("Egitim:", X_train.shape)
print("Gecici:", X_temp.shape)

groups_temp = groups.iloc[temp_idx]

splitter2 = GroupShuffleSplit(
    n_splits=1,
    test_size=0.50,
    random_state=42
)

val_idx, test_idx = next(
    splitter2.split(X_temp, y_temp, groups_temp)
)

X_val = X_temp.iloc[val_idx]
y_val = y_temp.iloc[val_idx]

X_test = X_temp.iloc[test_idx]
y_test = y_temp.iloc[test_idx]

print("Egitim:", X_train.shape)
print("Dogrulama:", X_val.shape)
print("Test:", X_test.shape)

print("Egitim sinif dagilimi:")
print(y_train.value_counts())

print("Dogrulama sinif dagilimi:")
print(y_val.value_counts())

print("Test sinif dagilimi:")
print(y_test.value_counts())
train_users = set(groups.iloc[train_idx])
val_users = set(groups_temp.iloc[val_idx])
test_users = set(groups_temp.iloc[test_idx])

print("Egitim - Dogrulama ortak:", len(train_users & val_users))
print("Egitim - Test ortak:", len(train_users & test_users))
print("Dogrulama - Test ortak:", len(val_users & test_users))

#ust kısım pandas ve sklearn ile veri hazırlama ve bölme işlemlerini yapıyor. Aşağıdaki kısımda ise model oluşturma ve eğitim işlemleri yapılabilir.

model = Pipeline([
    ("scaler", StandardScaler()),
    ("classifier", LogisticRegression(
        class_weight="balanced",
        max_iter=1000,
        random_state=42
    ))
])

model.fit(X_train, y_train)

print("Model egitimi tamamlandi.")

y_pred = model.predict(X_val)

print("Tahmin edilen degerler:")
print(y_pred[:10])

print("Gercek degerler:")
print(y_val.head(10))

print("Accuracy:", accuracy_score(y_val, y_pred))
print("Precision:", precision_score(y_val, y_pred, zero_division=0))
print("Recall:", recall_score(y_val, y_pred, zero_division=0))
print("F1 Score:", f1_score(y_val, y_pred, zero_division=0))

print("Confusion Matrix:")
print(confusion_matrix(y_val, y_pred))

y_prob = model.predict_proba(X_val)[:, 1]

print("ROC AUC:", roc_auc_score(y_val, y_prob))

# Farkli risk esik degerlerini belirleme
thresholds = [0.5, 0.6, 0.7, 0.8, 0.9]

# Her esik degeri icin model performansini olcme
for threshold in thresholds:

    # Risk skoru esik degerine esit veya buyukse 1, kucukse 0 olarak siniflandirma
    y_new = (y_prob >= threshold).astype(int)

    print("\nThreshold:", threshold)

    # Riskli tahminlerin ne kadarinin dogru oldugu
    print("Precision:",
          precision_score(y_val, y_new, zero_division=0))

    # Gercekten ayrilacak musterilerin yakalanma orani
    print("Recall:",
          recall_score(y_val, y_new, zero_division=0))

    # Precision ve Recall arasindaki denge
    print("F1:",
          f1_score(y_val, y_new, zero_division=0))

# 13. Random Forest modelinin olusturulmasi

rf_model = RandomForestClassifier(
    n_estimators=100,
    class_weight="balanced",
    random_state=42,
    n_jobs=-1
)

# Random Forest modelinin egitilmesi
rf_model.fit(X_train, y_train)

print("\nRandom Forest egitimi tamamlandi.")

# Dogrulama verileri uzerinde tahmin yapilmasi
rf_pred = rf_model.predict(X_val)

# Musterilerin risk skorlarinin hesaplanmasi
rf_prob = rf_model.predict_proba(X_val)[:, 1]

# Random Forest performansinin degerlendirilmesi
print("Accuracy:", accuracy_score(y_val, rf_pred))

print("Precision:", precision_score(y_val, rf_pred, zero_division=0))

print("Recall:", recall_score(y_val, rf_pred, zero_division=0))

print("F1:",f1_score(y_val, rf_pred, zero_division=0))

print("ROC AUC:", roc_auc_score(y_val, rf_prob))

print("Confusion Matrix:")
print(confusion_matrix(y_val, rf_pred))

# Dengesiz veri seti icin ek performans olcumu
print("Random Forest AP:",average_precision_score(y_val, rf_prob))

print("Logistic Regression AP:",average_precision_score(y_val, y_prob))

# 14. Random Forest icin farkli risk esiklerinin denenmesi

rf_thresholds = [0.01, 0.03, 0.05, 0.1,
                 0.15, 0.2, 0.3, 0.4, 0.5]

# Her esik degeri icin performans hesaplama
for threshold in rf_thresholds:

    # Risk skorlarini 0 ve 1 olarak siniflandirma
    rf_new = (rf_prob >= threshold).astype(int)

    print("\nRF Threshold:", threshold)

    # Riskli tahminlerin dogruluk orani
    print("Precision:",
          precision_score(y_val, rf_new, zero_division=0))

    # Ayrilacak musterileri yakalama orani
    print("Recall:",
          recall_score(y_val, rf_new, zero_division=0))

    # Precision ve Recall dengesi
    print("F1:",
          f1_score(y_val, rf_new, zero_division=0))


    # 15. Nihai risk esiginin belirlenmesi
final_threshold = 0.70

# Test verilerinin risk skorlarinin hesaplanmasi
test_prob = model.predict_proba(X_test)[:, 1]

# Secilen esik degerine gore siniflandirma
test_pred = (test_prob >= final_threshold).astype(int)

# Nihai model performansinin olculmesi
print("\nFINAL MODEL SONUCLARI")

print("Accuracy:", accuracy_score(y_test, test_pred))
print("Precision:", precision_score(y_test, test_pred, zero_division=0))
print("Recall:", recall_score(y_test, test_pred, zero_division=0))
print("F1:", f1_score(y_test, test_pred, zero_division=0))
print("ROC AUC:", roc_auc_score(y_test, test_prob))

print("Confusion Matrix:")
print(confusion_matrix(y_test, test_pred))

# 16. Modelin kaydedilecegi klasorun olusturulmasi
os.makedirs("models", exist_ok=True)

# Egitilmis modelin ve gerekli bilgilerin kaydedilmesi
joblib.dump({
    "model": model,
    "features": features,
    "threshold": final_threshold
}, "models/churn_model.joblib")

print("Model basariyla kaydedildi.")