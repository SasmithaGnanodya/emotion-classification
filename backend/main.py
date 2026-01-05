from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import tensorflow as tf
import numpy as np
from PIL import Image
import io
import json
import os
import google.generativeai as genai

app = FastAPI()

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables
model = None
labels = []
gemini_model_name = None

# Configure Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
else:
    print("Warning: GEMINI_API_KEY not set.")

@app.on_event("startup")
async def load_model():
    global model, labels, gemini_model_name
    model_path = "dog_emotion_model.h5"
    labels_path = "emotion_labels.json"
    
    try:
        print(f"Loading model from {model_path}...")
        model = tf.keras.models.load_model(model_path)
        print("Model loaded successfully.")
        
        with open(labels_path, "r") as f:
            labels = json.load(f)
        print(f"Labels loaded: {labels}")
        
    except Exception as e:
        print(f"Error loading model or labels: {e}")

    # Discover Gemini Model
    if GEMINI_API_KEY:
        try:
            print("Listing available Gemini models...")
            for m in genai.list_models():
                print(f"Found model: {m.name}")
                if 'generateContent' in m.supported_generation_methods:
                    gemini_model_name = m.name
                    print(f"Selected Gemini model: {gemini_model_name}")
                    break
            if not gemini_model_name:
                print("No suitable Gemini model found for generateContent.")
        except Exception as e:
            print(f"Error listing Gemini models: {e}")

@app.get("/")
def read_root():
    return {"message": "Dog Emotion Classification API is running"}

@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    if model is None:
        raise HTTPException(status_code=500, detail="Model not loaded")
    
    try:
        # Read and preprocess image
        contents = await file.read()
        image = Image.open(io.BytesIO(contents)).convert("RGB")
        image = image.resize((224, 224))
        img_array = np.array(image)
        img_array = img_array.astype("float32") / 255.0
        img_array = np.expand_dims(img_array, axis=0)
        
        # Predict Emotion
        predictions = model.predict(img_array)
        probabilities = predictions[0]
        predicted_class_index = np.argmax(probabilities)
        predicted_class = labels[predicted_class_index]
        confidence = float(probabilities[predicted_class_index])
        
        # Get Analysis from Gemini
        analysis = "Gemini API Key not configured."
        if GEMINI_API_KEY:
            if gemini_model_name:
                try:
                    gemini_model = genai.GenerativeModel(gemini_model_name)
                    prompt = (f"I have predicted that a dog is feeling '{predicted_class}'. "
                              f"Format the response in Markdown. "
                              f"Use '### 🧠 Insight' for a brief explanation of this emotion. "
                              f"Use '### 📋 Care Tips' for 3 key instructions on how to interact/care for them."
                              f"Keep the tone professional and helpful.")
                    response = gemini_model.generate_content(prompt)
                    analysis = response.text
                except Exception as e:
                    print(f"Gemini Error using {gemini_model_name}: {e}")
                    analysis = f"Could not generate analysis: {str(e)}"
            else:
                 analysis = "No available Gemini model found for this API Key."

        return {
            "emotion": predicted_class,
            "confidence": confidence,
            "analysis": analysis
        }
        
    except Exception as e:
        print(f"Prediction error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
