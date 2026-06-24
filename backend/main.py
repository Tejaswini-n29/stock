from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import yfinance as yf
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

app = FastAPI()

# ✅ CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 📊 Data + Features
def get_data(stock):
    data = yf.download(stock, period="2y")

    data["MA10"] = data["Close"].rolling(10).mean()
    data["MA50"] = data["Close"].rolling(50).mean()
    data["Return"] = data["Close"].pct_change()
    data["Volatility"] = data["High"] - data["Low"]

    data["Target"] = (data["Close"].shift(-1) > data["Close"]).astype(int)

    data = data.dropna()

    return data


# 🤖 Train Model (with proper split)
def train_model(data):

    X = data[[
        "Open", "High", "Low", "Close", "Volume",
        "MA10", "MA50", "Return", "Volatility"
    ]]
    y = data["Target"]

    # ✅ Train-test split (IMPORTANT FIX)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, shuffle=False
    )

    model = RandomForestClassifier(n_estimators=100, class_weight="balanced")
    model.fit(X_train, y_train)

    return model


# 🔮 Prediction
@app.get("/predict")
def predict(stock: str):

    data = get_data(stock)
    model = train_model(data)

    latest = data[[
        "Open", "High", "Low", "Close", "Volume",
        "MA10", "MA50", "Return", "Volatility"
    ]].tail(5)

    probs = model.predict_proba(latest)

    avg_up = probs[:, 1].mean() * 100
    avg_down = probs[:, 0].mean() * 100

    if avg_up > avg_down:
        final = "UPTREND 📈"
    else:
        final = "DOWNTREND 📉"

    return {
        "stock": stock,
        "final_prediction": final,
        "uptrend": f"{avg_up:.2f}%",
        "downtrend": f"{avg_down:.2f}%"
    }