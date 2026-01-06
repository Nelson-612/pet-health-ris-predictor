from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from schemas import PetInput, PredictResponse
from risk_rules import predict_all

app = FastAPI(title="Pet Health Risk Predictor", version="0.1.0")

# Allow local frontend to call the API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # for MVP; tighten later
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/predict", response_model=PredictResponse)
def predict(pet: PetInput):
    results = predict_all(pet.model_dump())
    return {
        **results,
        "disclaimer": (
            "This tool provides educational risk estimates only and is not veterinary medical advice. "
            "If your pet is sick or you are concerned, contact a licensed veterinarian."
        ),
    }
