from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import pandas as pd
import numpy as np
from PIL import Image
import random

# ===============================
# DISEASE KNOWLEDGE BASE
# ===============================
DISEASE_INFO = {
    "Bovine Tuberculosis": {
        "description": "A chronic infectious disease of cattle caused by bacteria, primarily affecting the respiratory system.",
        "causes": "Mycobacterium bovis bacteria.",
        "symptoms": "Weakness, loss of appetite, weight loss, fluctuating fever, intermittent hacking cough.",
        "treatment": "Treatment is usually not recommended due to eradication programs; infected animals are typically culled.",
        "precautions": "Regular testing, quarantining new animals, strict farm biosecurity.",
        "medicine": "N/A (Culling is standard protocol)"
    },
    "Bovine Respiratory Disease": {
        "description": "A complex, bacterial and viral infection causing pneumonia in calves and cattle.",
        "causes": "Stress combined with viral agents (BRSV, PI3) and bacterial agents (Mannheimia haemolytica).",
        "symptoms": "Fever, depression, lack of appetite, dullness, respiratory distress.",
        "treatment": "Early intervention with broad-spectrum antibiotics and anti-inflammatory drugs.",
        "precautions": "Reduce stress during transport, ensure proper vaccination and good ventilation.",
        "medicine": "Tulathromycin, Enrofloxacin, Flunixin meglumine (Consult Vet)"
    },
    "Equine Influenza": {
        "description": "A highly contagious viral respiratory disease in horses.",
        "causes": "Equine influenza virus strains.",
        "symptoms": "High fever, dry hacking cough, nasal discharge, lethargy.",
        "treatment": "Complete rest, supportive care, and ensuring adequate hydration in a dust-free environment.",
        "precautions": "Regular vaccination, isolating infected horses, disinfecting stables.",
        "medicine": "NSAIDs (like Phenylbutazone) for fever; antibiotics only for secondary bacterial infections."
    },
    "Canine Parvovirus": {
        "description": "A highly contagious viral illness that affects dogs, particularly attacking the intestines.",
        "causes": "Canine parvovirus type 2 (CPV-2).",
        "symptoms": "Severe, bloody diarrhea, lethargy, anorexia, fever, vomiting, severe weight loss.",
        "treatment": "Intensive veterinary hospitalization, IV fluids to prevent dehydration.",
        "precautions": "Strict vaccination schedule for puppies, avoiding contaminated areas.",
        "medicine": "IV crystalloids, Maropitant (Cerenia), Metronidazole for secondary infections."
    },
    "Caprine Arthritis Encephalitis": {
        "description": "A viral disease in goats causing chronic joint disease or encephalitis.",
        "causes": "Caprine arthritis encephalitis virus (CAEV), a lentivirus.",
        "symptoms": "Swollen joints, lameness, weight loss, pneumonia; paralysis in young kids.",
        "treatment": "No specific cure; supportive care is used to keep the animal comfortable.",
        "precautions": "Culling infected animals, feeding kids heat-treated colostrum.",
        "medicine": "NSAIDs (like Meloxicam) for pain management."
    },
    "Canine Distemper": {
        "description": "A severe and contagious disease caused by a virus that attacks the respiratory, GI, and nervous systems of dogs.",
        "causes": "Canine distemper virus (Paramyxovirus).",
        "symptoms": "Pus-like discharge from eyes, fever, nasal discharge, coughing, lethargy, reduced appetite, and vomiting.",
        "treatment": "Supportive care to prevent secondary infections and control neurologic symptoms.",
        "precautions": "Core vaccination is critical, isolate infected animals immediately.",
        "medicine": "Broad-spectrum antibiotics, IV fluids, anticonvulsants (for seizures)."
    },
    "Scrapie": {
        "description": "A fatal, degenerative disease affecting the central nervous system of sheep and goats.",
        "causes": "Prions (abnormally folded proteins).",
        "symptoms": "Lip smacking, altered gaits, convulsive collapse, severe itching leading to wool loss.",
        "treatment": "No treatment or cure is available. The disease is universally fatal.",
        "precautions": "Selective breeding for genetic resistance, reporting suspected cases, strict culling.",
        "medicine": "None"
    },
    "Swine Influenza": {
        "description": "A highly contagious acute respiratory disease of pigs.",
        "causes": "Type A influenza viruses.",
        "symptoms": "Sudden onset of fever, depression, coughing, discharge from the nose/eyes, breathing difficulties.",
        "treatment": "Supportive care, reducing stress, and treating any secondary bacterial infections.",
        "precautions": "Routine vaccination, strict biosecurity, and proper barn ventilation.",
        "medicine": "Water-soluble antibiotics (for secondary infections), antipyretics for fever."
    }
}

# ===============================
# CREATE APP
# ===============================
app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": "*"}})

# ===============================
# LOAD MODEL & COLUMNS
# ===============================
model = pickle.load(open("animal_disease_model.pkl", "rb"))
columns = pickle.load(open("columns.pkl", "rb"))

# ===============================
# HOME ROUTE
# ===============================
@app.route("/")
def home():
    return jsonify({
        "message": "✅ Animal Disease Prediction API Running"
    })

# ===============================
# METADATA ROUTE
# ===============================
@app.route("/metadata", methods=["GET"])
def metadata():
    metadata_data = {
        "animals": [
            {"label": "Cow", "value": 1},
            {"label": "Dog", "value": 2},
            {"label": "Goat", "value": 3},
            {"label": "Horse", "value": 4},
            {"label": "Pig", "value": 5},
            {"label": "Cat", "value": 6},
            {"label": "Chicken", "value": 8},
            {"label": "Sheep", "value": 7}
        ],
        "symptoms": [
            {"label": "Fever", "value": 1},
            {"label": "Cough", "value": 6},
            {"label": "Breathing Problem", "value": 5},
            {"label": "Vomiting", "value": 8},
            {"label": "Diarrhea", "value": 15},
            {"label": "Skin Infection", "value": 12},
            {"label": "Weakness", "value": 14},
            {"label": "Loss of Appetite", "value": 7},
            {"label": "Eye Infection", "value": 13}
        ],
        "diseases": list(DISEASE_INFO.keys())
    }
    return jsonify(metadata_data)

# ===============================
# PREDICTION ROUTE (FORM)
# ===============================
@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.json
        
        input_df = pd.DataFrame([data])
        input_df = input_df.reindex(columns=columns, fill_value=0)

        prediction = model.predict(input_df)
        predicted_disease = str(prediction[0])
        
        details = DISEASE_INFO.get(predicted_disease, {
            "description": "Details not available in the database.",
            "causes": "N/A",
            "symptoms": "N/A",
            "treatment": "N/A",
            "precautions": "N/A",
            "medicine": "N/A"
        })

        return jsonify({
            "success": True,
            "prediction": predicted_disease,
            "details": details
        })

    except Exception as e:
        print("\n========== ERROR ==========")
        print(str(e))
        return jsonify({
            "success": False,
            "error": str(e)
        })

# ===============================
# IMAGE PREDICTION ROUTE
# ===============================
@app.route("/predict-image", methods=["POST"])
def predict_image():
    try:
        if "file" not in request.files:
            return jsonify({
                "success": False,
                "error": "No file uploaded"
            })

        file = request.files["file"]

        img = Image.open(file).convert("RGB")
        img = img.resize((224, 224))
        img = np.array(img) / 255.0
        img = np.expand_dims(img, axis=0)

        # Temporary random prediction from our existing database keys
        # Taaki aap UI test kar sako proper details ke sath
        predicted_disease = random.choice(list(DISEASE_INFO.keys()))
        
        details = DISEASE_INFO.get(predicted_disease, {
            "description": "Details not available.",
            "causes": "N/A",
            "symptoms": "N/A",
            "treatment": "N/A",
            "precautions": "N/A",
            "medicine": "N/A"
        })

        return jsonify({
            "success": True,
            "image_prediction": predicted_disease,
            "details": details
        })

    except Exception as e:
        print("\n========== IMAGE ERROR ==========")
        print(str(e))
        return jsonify({
            "success": False,
            "error": str(e)
        })

# ===============================
# RUN APP
# ===============================
if __name__ == "__main__":
    app.run(debug=True)