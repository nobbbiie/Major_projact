import os
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report


def main():
    print("Loading data...")
    csv_path = "quiz_training_data.csv"
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Training data not found: {csv_path}")

    # 1. Load data
    df = pd.read_csv(csv_path)
    print("Data shape:", df.shape)
    print(df.head())

    # 2. Define features and target
    feature_cols = ["domain", "q1", "q2", "q3", "q4", "q5"]
    target_col = "level"

    X = df[feature_cols]
    y = df[target_col]

    # 3. Preprocessing: one-hot encode domain, pass numeric features as-is
    categorical_features = ["domain"]
    numeric_features = ["q1", "q2", "q3", "q4", "q5"]

    preprocess = ColumnTransformer(
        transformers=[
            ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features),
            ("num", "passthrough", numeric_features),
        ]
    )

    # 4. Model
    clf = RandomForestClassifier(
        n_estimators=200,
        max_depth=None,
        random_state=42,
    )

    # 5. Pipeline: preprocess -> classifier
    model = Pipeline(steps=[
        ("preprocess", preprocess),
        ("classifier", clf),
    ])

    # 6. Train-test split (robust for small datasets)
    n_samples = len(df)
    n_classes = y.nunique()
    desired_test_size = 0.2
    test_size = desired_test_size
    stratify_option = None

    # Check if we can safely stratify
    if int(n_samples * desired_test_size) >= n_classes:
        stratify_option = y
        print(
            f"Using stratified split with test_size={desired_test_size}, "
            f"samples={n_samples}, classes={n_classes}"
        )
    else:
        # fallback: no stratify, slightly bigger test split
        test_size = max(0.3, n_classes / n_samples)
        print(
            "Not enough samples for stratified split. "
            f"Using non-stratified split with test_size={test_size:.2f}, "
            f"samples={n_samples}, classes={n_classes}"
        )

    print("Splitting data...")
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=test_size,
        random_state=42,
        stratify=stratify_option,
    )

    # 7. Fit model
    print("Training model...")
    model.fit(X_train, y_train)

    # 8. Evaluate
    print("Evaluating model...")
    y_pred = model.predict(X_test)
    print("=== Classification report ===")
    print(classification_report(y_test, y_pred))

    # 9. Save trained model
    out_file = "quiz_level_model.pkl"
    print(f"Saving model to {out_file} ...")
    joblib.dump(model, out_file)

    size_bytes = os.path.getsize(out_file)
    print(f"Saved model size: {size_bytes} bytes")
    print("Done.")


if __name__ == "__main__":
    main()
