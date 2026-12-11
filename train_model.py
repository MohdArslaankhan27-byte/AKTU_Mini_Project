
import pandas as pd
import random
import joblib

from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

# Generate sample student dataset
data = []

for i in range(500):
    study_hours = round(random.uniform(0, 10), 1)
    attendance = random.randint(40, 100)
    previous_marks = random.randint(10, 100)

    score = (
        study_hours * 4 +
        attendance * 0.25 +
        previous_marks * 0.35
    )

    result = 1 if score >= 40 else 0

    data.append([
        study_hours,
        attendance,
        previous_marks,
        result
    ])

# Convert data into DataFrame
df = pd.DataFrame(data, columns=[
    "study_hours",
    "attendance",
    "previous_marks",
    "result"
])

# Separate features and target
X = df[[
    "study_hours",
    "attendance",
    "previous_marks"
]]

y = df["result"]

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Train model
model = DecisionTreeClassifier(max_depth=4, random_state=42)
model.fit(X_train, y_train)

# Evaluate model
predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

print("Model training completed!")
print("Model accuracy:", accuracy * 100, "%")

# Save model
joblib.dump(model, "model.pkl")

print("Model saved successfully!")
