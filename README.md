# Vivasayi Nanban / விவசாயி நண்பன்

A working bilingual (Tamil + English) Streamlit web app for plant-leaf disease screening and local weather information.

## Features
- Switch the complete app interface between Tamil and English.
- Upload a leaf image and run a pretrained plant-disease image classifier.
- Display top 3 predictions and model confidence.
- Provide translated disease screening notes, treatment-oriented crop-care guidance and Tamil traditional agricultural knowledge.
- Search weather by town/district, show current conditions and a 5-day forecast.
- Show weather-informed irrigation prompts.
- Keep analysis history for the current session and export it as CSV.
- Responsive layout for desktop and mobile browsers.

## Requirements
- Python 3.10 or 3.11
- Internet connection for model download and weather APIs
- CPU works; a compatible CUDA GPU can accelerate inference.

## Install and run

### Windows
```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

### macOS / Linux
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

Open the local Streamlit URL printed in the terminal (usually http://localhost:8501).

## Pretrained model
Hugging Face model: `linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification`

The model weights are downloaded automatically on first launch. The first run may take time. If the model repository changes or is unavailable, check the model page and update `MODEL_ID` in `app.py`.

## Weather API
Weather and town lookup use the public Open-Meteo geocoding and forecast APIs. The app asks the user to enter a town/district and does not request GPS permission.

## Publish to GitHub
1. Create a new GitHub repository.
2. Extract this ZIP into a folder.
3. Open a terminal in that folder and run:

```bash
git init
git add .
git commit -m "Add bilingual Vivasayi Nanban app"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
git push -u origin main
```

## Deploy online
1. Visit https://share.streamlit.io/
2. Choose **New app** and connect your GitHub repository.
3. Select branch `main` and main file `app.py`.
4. Click **Deploy**.

This is a mobile-friendly web app, not a native Android APK. You can open the deployed URL on Android and use your browser's **Add to Home screen** option.

## Safety and limitations
- The classifier is a screening aid, not a confirmed diagnosis. A photo may not distinguish disease, pests, nutrient deficiency, water stress, sun/chemical injury or other causes.
- The crop selector is contextual; it does not retrain or condition the pretrained model.
- Treatment guidance is general crop-care and integrated-management information. It does not prescribe chemical products or doses.
- Traditional knowledge notes are cultural/agricultural context, not claims of proven cures. Neem products may help manage some pests but are not a universal treatment for plant disease.
- Confirm diagnosis and any pesticide/fungicide choice with a local KVK/agriculture extension officer. Follow product labels, PPE and pre-harvest intervals.
- Fertilizer selection should be based on soil testing and crop stage, not an image alone.
- History is session-only; download the CSV to keep a copy.
- Voice input/output is not built into this version; use device text-to-speech/accessibility to read the on-screen Tamil text.

## License
MIT
