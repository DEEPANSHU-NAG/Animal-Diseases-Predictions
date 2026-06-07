import React, { useState, useEffect } from "react";
import axios from "axios";
import "./App.css";

function App() {
  // ===============================
  // STATES
  // ===============================
  const [activeTab, setActiveTab] = useState("manual"); // 'manual' or 'image'
  
  const [formData, setFormData] = useState({
    Animal_Type: "",
    Symptom_1: "",
    Symptom_2: "",
    Appetite_Loss: "",
    Age: "",
    Weight: ""
  });

  const [result, setResult] = useState(null);
  const [symptoms, setSymptoms] = useState([]);
  const [animals, setAnimals] = useState([]);

  const [image, setImage] = useState(null);
  const [imageResult, setImageResult] = useState(null);

  // ===============================
  // LOAD DROPDOWN DATA
  // ===============================
  useEffect(() => {
    axios.get("http://localhost:5000/metadata")
      .then((res) => {
        setSymptoms(res.data.symptoms);
        setAnimals(res.data.animals);
      })
      .catch((err) => {
        console.log("Metadata Error:", err);
      });
  }, []);

  // ===============================
  // HANDLERS
  // ===============================
  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value
    });
  };

  const handleSubmit = async () => {
    if (!formData.Animal_Type || !formData.Symptom_1) {
      alert("Please select required fields!");
      return;
    }

    try {
      const res = await axios.post("http://localhost:5000/predict", formData);
      setResult({
        name: res.data.prediction,
        details: res.data.details
      });
    } catch (error) {
      console.error(error);
      alert("Error connecting to backend");
    }
  };

  const handleImageChange = (e) => {
    setImage(e.target.files[0]);
    setImageResult(null);
  };

  const handleImageUpload = async () => {
    if (!image) {
      alert("Please select an image!");
      return;
    }

    const imgData = new FormData();
    imgData.append("file", image);

    try {
      const res = await axios.post("http://localhost:5000/predict-image", imgData);
      setImageResult({
        name: res.data.image_prediction,
        details: res.data.details
      });
    } catch (error) {
      console.error(error);
      alert("Image upload failed");
    }
  };

  // Determine which result to show based on active tab
  const currentResult = activeTab === "manual" ? result : imageResult;

  // ===============================
  // UI
  // ===============================
  return (
    <div className="app-wrapper">
      
      {/* HEADER */}
      <header className="app-header">
        <h1>🐾 VetAI Predictor</h1>
        <p>Advanced Veterinary Diagnostic & Care System</p>
      </header>

      {/* MAIN CONTENT AREA */}
      <div className="main-content">
        
        {/* ===============================
            LEFT PANEL: INPUTS
        =============================== */}
        <div className="card left-panel">
          
          {/* TABS */}
          <div className="tabs">
            <div 
              className={`tab ${activeTab === "manual" ? "active" : ""}`}
              onClick={() => setActiveTab("manual")}
            >
              📝 Manual Entry
            </div>
            <div 
              className={`tab ${activeTab === "image" ? "active" : ""}`}
              onClick={() => setActiveTab("image")}
            >
              📷 Image Scan
            </div>
          </div>

          {/* TAB CONTENT: MANUAL ENTRY */}
          {activeTab === "manual" && (
            <div className="form-content">
              
              <div className="form-group">
                <label>Animal Type</label>
                <select name="Animal_Type" onChange={handleChange} value={formData.Animal_Type}>
                  <option value="">Select Animal</option>
                  {animals.map((a, i) => (
                    <option key={i} value={a.value}>{a.label}</option>
                  ))}
                </select>
              </div>

              <div className="form-group">
                <label>Age (Years)</label>
                <input type="number" name="Age" placeholder="e.g. 4" onChange={handleChange} value={formData.Age} />
              </div>

              <div className="form-group">
                <label>Primary Symptom</label>
                <select name="Symptom_1" onChange={handleChange} value={formData.Symptom_1}>
                  <option value="">Select Symptom</option>
                  {symptoms.map((s, i) => (
                    <option key={i} value={s.value}>{s.label}</option>
                  ))}
                </select>
              </div>

              <div className="form-row">
                <div className="form-group col">
                  <label>Secondary Symptom</label>
                  <select name="Symptom_2" onChange={handleChange} value={formData.Symptom_2}>
                    <option value="">Select Symptom</option>
                    {symptoms.map((s, i) => (
                      <option key={i} value={s.value}>{s.label}</option>
                    ))}
                  </select>
                </div>
                <div className="form-group col">
                  <label>Appetite Loss?</label>
                  <select name="Appetite_Loss" onChange={handleChange} value={formData.Appetite_Loss}>
                    <option value="">Select</option>
                    <option value="1">Yes</option>
                    <option value="0">No</option>
                  </select>
                </div>
              </div>

              <div className="form-group">
                <label>Weight (Kg)</label>
                <input type="number" name="Weight" placeholder="e.g. 25" onChange={handleChange} value={formData.Weight} />
              </div>

              <button className="btn-primary" onClick={handleSubmit}>
                Generate Diagnosis
              </button>
            </div>
          )}

          {/* TAB CONTENT: IMAGE SCAN */}
          {activeTab === "image" && (
            <div className="form-content">
              <div className="dropzone">
                <p>Click or Drag image here</p>
                <input type="file" onChange={handleImageChange} accept="image/*" />
              </div>
              
              <button className="btn-secondary" onClick={handleImageUpload}>
                Scan Image with AI
              </button>
            </div>
          )}

        </div>

        {/* ===============================
            RIGHT PANEL: RESULTS
        =============================== */}
        <div className={`card right-panel ${!currentResult ? "empty" : "filled"}`}>
          
          {!currentResult ? (
            <div className="empty-state">
              <h3>System Ready</h3>
              <p>Enter clinical signs or upload an X-ray/photo to generate a comprehensive medical report.</p>
            </div>
          ) : (
            <div className="result-content">
              <h2 className="diagnosis-title">Diagnosis: {currentResult.name}</h2>
              <hr className="divider" />
              
              <div className="detail-item">
                <strong>📖 Description</strong>
                <p>{currentResult.details.description}</p>
              </div>
              
              <div className="detail-item">
                <strong>🦠 Causes</strong>
                <p>{currentResult.details.causes}</p>
              </div>
              
              <div className="detail-item">
                <strong>🤒 Symptoms</strong>
                <p>{currentResult.details.symptoms}</p>
              </div>
              
              <div className="detail-item">
                <strong>🩺 Treatment</strong>
                <p>{currentResult.details.treatment}</p>
              </div>
              
              <div className="detail-item">
                <strong>🛡️ Precautions</strong>
                <p>{currentResult.details.precautions}</p>
              </div>
              
              <div className="detail-item">
                <strong>💊 Medicine</strong>
                <p>{currentResult.details.medicine}</p>
              </div>
            </div>
          )}
          
        </div>

      </div>
    </div>
  );
}

export default App;