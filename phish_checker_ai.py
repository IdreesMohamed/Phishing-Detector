import pickle

# Load trained model
model = pickle.load(open("url_model.pkl", "rb"))

# Feature extractor (same as training)
def extract_features(url):
    url = url.lower()
    return [
        len(url),
        sum(c.isdigit() for c in url),
        sum(k in url for k in ['login','verify','update','secure','account','bank']),
        url.count('.'),
        '@' in url,
        url.replace('http://','').replace('https://','').replace('www.','').replace('.','').isdigit()
    ]

def check_url(url):
    features = extract_features(url)
    pred = model.predict([features])[0]
    conf = model.predict_proba([features])[0][1]*100  # confidence of phishing
    return bool(pred), conf
