import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import pickle

# Load dataset (columns: url,label)
df = pd.read_csv("dataset.csv")
df['url'] = df['url'].str.strip().str.lower()

# Feature extraction
def extract_features(url):
    url = url.lower()
    return [
        len(url),                                 # URL length
        sum(c.isdigit() for c in url),            # Number of digits
        sum(k in url for k in ['login','verify','update','secure','account','bank']),  # suspicious keywords
        url.count('.'),                            # number of dots
        '@' in url,                               # presence of @
        url.replace('http://','').replace('https://','').replace('www.','').replace('.','').isdigit()  # is IP
    ]

X = df['url'].apply(extract_features).tolist()
y = (df['label'] == 'phishing').astype(int)  # phishing=1, safe=0

# Train model
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X, y)

# Save model
pickle.dump(model, open("url_model.pkl", "wb"))
print("Model trained and saved as url_model.pkl")
