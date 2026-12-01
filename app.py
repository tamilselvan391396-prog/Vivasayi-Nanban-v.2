import streamlit as st
from PIL import Image
import requests
import torch
import pandas as pd
from datetime import datetime
from transformers import pipeline

st.set_page_config(page_title="விவசாயி நண்பன் | Vivasayi Nanban", page_icon="🌿", layout="wide")

# All user-facing copy is available in Tamil and English.
TEXT = {
    "English": {
        "app_title": "Vivasayi Nanban",
        "tagline": "AI plant health assistant for smarter farming",
        "language": "Language / மொழி",
        "tab_diagnose": "🔬 Disease detection",
        "tab_weather": "🌦️ Weather & climate",
        "tab_history": "📚 Plant health history",
        "tab_guide": "🌱 Farm guidance",
        "crop": "Select crop",
        "upload": "Upload a clear leaf photo",
        "photo_tip": "Tip: photograph the whole leaf in natural light, in focus, against a plain background.",
        "analyse": "Analyse plant",
        "loading": "Loading AI model and analysing image…",
        "model_error": "Could not load the AI model. Check your internet connection and try again.",
        "report": "AI diagnosis report",
        "waiting": "Upload a photo and analyse it to see the report here.",
        "warning": "AI predictions are screening suggestions, not confirmed diagnoses. Similar symptoms can have different causes.",
        "confidence": "Model confidence",
        "treatment": "Recommended crop-care steps",
        "symptoms": "Possible symptoms",
        "traditional": "Tamil traditional agricultural knowledge",
        "other_predictions": "Other possible predictions",
        "location": "Town / district",
        "get_weather": "Get local weather",
        "not_found": "Location not found. Try a nearby town or district.",
        "weather_error": "Weather service unavailable. Please try again later.",
        "current": "Current conditions",
        "humidity": "Humidity",
        "rain": "Rainfall",
        "wind": "Wind speed",
        "max": "Maximum",
        "min": "Minimum",
        "rain_chance": "Rain probability",
        "rain_mm": "Rain (mm)",
        "date": "Date",
        "forecast": "5-day forecast",
        "irrigation": "Irrigation suggestion",
        "weather_note": "Weather information is regional guidance, not a measurement from your field.",
        "history_empty": "Your analyses from this session will appear here. Download the CSV to keep a copy.",
        "download": "Download history as CSV",
        "clear": "Clear session history",
        "crop_guide": "General crop-care guidance",
        "crop_guide_text": "Scout fields regularly, remove heavily affected plant parts, clean tools, maintain suitable spacing and use healthy planting material.",
        "fertilizer": "Fertilizer and nutrient guidance",
        "fertilizer_text": "Do not choose fertilizer from a leaf photo alone. Use a soil test, crop stage and local agricultural recommendations.",
        "voice": "Tamil voice support",
        "voice_text": "Use your phone's built-in text-to-speech or screen reader to hear Tamil advice aloud. In-app voice input is not included in this version.",
        "expert": "For pesticide or fungicide selection, consult your local KVK/agriculture extension officer. Follow the registered product label, protective equipment and pre-harvest interval.",
        "healthy_title": "No clear disease pattern detected",
        "healthy_symptoms": "The uploaded image does not show a clear disease pattern. Continue regular monitoring.",
        "healthy_treatment": "Continue balanced irrigation, field sanitation and routine inspection. Avoid unnecessary spraying.",
        "healthy_traditional": "Neem-based preparations are used in some pest-management practices; they are not needed as a disease treatment when no disease is evident.",
        "bacterial_title": "Possible bacterial leaf spot",
        "bacterial_symptoms": "Small water-soaked spots may enlarge or turn brown. Other causes can look similar.",
        "bacterial_treatment": "Remove badly affected leaves and dispose of them safely. Avoid overhead irrigation and prolonged leaf wetness. Confirm the disease before choosing a registered crop-specific product.",
        "bacterial_traditional": "Neem-based products may help manage some pests, but they are not a proven cure for bacterial plant disease.",
        "fungal_title": "Possible fungal disease",
        "fungal_symptoms": "Fungal diseases may cause spots, powdery growth, rust-like marks or blighting.",
        "fungal_treatment": "Remove affected plant parts, clean tools and improve airflow. Reduce prolonged leaf wetness. Confirm the crop and disease with a local expert before selecting a registered fungicide.",
        "fungal_traditional": "Neem-based practices may help with some pests; they are not a proven treatment for fungal disease.",
        "general_title": "Needs field confirmation",
        "general_symptoms": "The AI label is a clue only. Nutrient, pest, weather and chemical stress can look similar.",
        "general_treatment": "Record crop age, symptom onset and how widely it has spread. Consult a KVK or agriculture officer before applying treatment.",
        "general_traditional": "Traditional practices vary by crop and region. Do not spray unverified homemade mixtures over large areas.",
        "irrigate_rain": "Rain is expected or has been recorded. Check soil moisture before watering and avoid waterlogging.",
        "irrigate_hot": "Hot and dry conditions: check soil moisture early in the morning and use suitable mulch where appropriate.",
        "irrigate_normal": "Irrigate according to crop stage and soil moisture rather than a fixed calendar.",
        "footer": "Educational decision-support prototype. AI results are not a substitute for an agronomist."
    },
    "Tamil": {
        "app_title": "விவசாயி நண்பன்",
        "tagline": "சிறந்த விவசாயத்திற்கான AI பயிர் ஆரோக்கிய உதவியாளர்",
        "language": "மொழி / Language",
        "tab_diagnose": "🔬 நோய் கண்டறிதல்",
        "tab_weather": "🌦️ வானிலை & காலநிலை",
        "tab_history": "📚 பயிர் ஆரோக்கிய வரலாறு",
        "tab_guide": "🌱 விவசாய வழிகாட்டி",
        "crop": "பயிரைத் தேர்ந்தெடுக்கவும்",
        "upload": "தெளிவான இலைப் படத்தைப் பதிவேற்றவும்",
        "photo_tip": "குறிப்பு: முழு இலையையும் இயற்கை வெளிச்சத்தில் தெளிவாகப் படம் எடுக்கவும்.",
        "analyse": "பயிரை ஆய்வு செய்",
        "loading": "AI மாதிரி ஏற்றப்பட்டு படம் ஆய்வு செய்யப்படுகிறது…",
        "model_error": "AI மாதிரியை ஏற்ற முடியவில்லை. இணைய இணைப்பைச் சரிபார்த்து மீண்டும் முயற்சிக்கவும்.",
        "report": "AI நோய் அறிக்கை",
        "waiting": "படத்தைப் பதிவேற்றி ஆய்வு செய்தால் அறிக்கை இங்கே தோன்றும்.",
        "warning": "AI கணிப்பு ஒரு ஆரம்பக் குறிப்பு மட்டுமே; உறுதியான நோயறிதல் அல்ல. ஒரே அறிகுறி பல காரணங்களால் ஏற்படலாம்.",
        "confidence": "மாதிரியின் நம்பிக்கை மதிப்பு",
        "treatment": "பரிந்துரைக்கப்படும் பயிர் பராமரிப்பு",
        "symptoms": "சாத்தியமான அறிகுறிகள்",
        "traditional": "தமிழ் பாரம்பரிய வேளாண் அறிவு",
        "other_predictions": "மற்ற சாத்தியமான கணிப்புகள்",
        "location": "ஊர் / மாவட்டம்",
        "get_weather": "உள்ளூர் வானிலையைப் பெறு",
        "not_found": "இடம் கிடைக்கவில்லை. அருகிலுள்ள ஊர் அல்லது மாவட்டத்தை முயற்சிக்கவும்.",
        "weather_error": "வானிலை சேவையை அணுக முடியவில்லை. பின்னர் முயற்சிக்கவும்.",
        "current": "தற்போதைய வானிலை",
        "humidity": "காற்றின் ஈரப்பதம்",
        "rain": "மழைப்பொழிவு",
        "wind": "காற்றின் வேகம்",
        "max": "அதிகபட்சம்",
        "min": "குறைந்தபட்சம்",
        "rain_chance": "மழை வாய்ப்பு",
        "rain_mm": "மழை (மி.மீ.)",
        "date": "தேதி",
        "forecast": "5 நாள் முன்னறிவிப்பு",
        "irrigation": "நீர்ப்பாசன ஆலோசனை",
        "weather_note": "வானிலைத் தகவல் பொதுவான பகுதி முன்னறிவிப்பு மட்டுமே; உங்கள் வயலின் நேரடி அளவீடு அல்ல.",
        "history_empty": "இந்த அமர்வில் செய்த ஆய்வுகள் இங்கே தோன்றும். பதிவை வைத்திருக்க CSV-ஆகப் பதிவிறக்கவும்.",
        "download": "வரலாற்றை CSV-ஆகப் பதிவிறக்கு",
        "clear": "இந்த அமர்வின் வரலாற்றை அழி",
        "crop_guide": "பொதுவான பயிர் பராமரிப்பு வழிகாட்டி",
        "crop_guide_text": "வயலை அடிக்கடி கண்காணிக்கவும்; கடுமையாகப் பாதிக்கப்பட்ட பகுதிகளை அகற்றவும்; கருவிகளைச் சுத்தம் செய்யவும்; சரியான இடைவெளி மற்றும் ஆரோக்கியமான நடவுப் பொருட்களைப் பயன்படுத்தவும்.",
        "fertilizer": "உரம் மற்றும் ஊட்டச்சத்து வழிகாட்டி",
        "fertilizer_text": "இலைப் படத்தை மட்டும் வைத்து உரத்தைத் தேர்வு செய்ய வேண்டாம். மண் பரிசோதனை, பயிரின் வளர்ச்சி நிலை மற்றும் உள்ளூர் வேளாண் பரிந்துரைகளைப் பின்பற்றவும்.",
        "voice": "தமிழ் குரல் ஆதரவு",
        "voice_text": "தமிழ் ஆலோசனைகளை ஒலியாகக் கேட்க உங்கள் மொபைலின் Text-to-Speech அல்லது Screen Reader வசதியைப் பயன்படுத்தவும். இந்தப் பதிப்பில் செயலிக்குள் குரல் உள்ளீடு இல்லை.",
        "expert": "பூச்சிக்கொல்லி அல்லது பூஞ்சைக்கொல்லி தேர்வுக்கு KVK / வேளாண் விரிவாக்க அலுவலரை அணுகவும். பதிவு செய்யப்பட்ட தயாரிப்பின் லேபிள், பாதுகாப்பு உபகரணங்கள் மற்றும் அறுவடைக்கு முன் காத்திருப்பு காலத்தைப் பின்பற்றவும்.",
        "healthy_title": "தெளிவான நோய் அறிகுறி தெரியவில்லை",
        "healthy_symptoms": "பதிவேற்றிய படத்தில் தெளிவான நோய் அறிகுறி தெரியவில்லை. தொடர்ந்து கண்காணிக்கவும்.",
        "healthy_treatment": "சீரான நீர்ப்பாசனம், வயல் சுத்தம் மற்றும் வழக்கமான கண்காணிப்பைத் தொடரவும். தேவையற்ற தெளிப்பைத் தவிர்க்கவும்.",
        "healthy_traditional": "சில பூச்சி மேலாண்மை முறைகளில் வேப்பம் சார்ந்த தயாரிப்புகள் பயன்படுத்தப்படுகின்றன. நோய் அறிகுறி இல்லாதபோது அவற்றை நோய் மருந்தாகப் பயன்படுத்தத் தேவையில்லை.",
        "bacterial_title": "பாக்டீரியா இலைப்புள்ளி இருக்கலாம்",
        "bacterial_symptoms": "சிறிய நீர் நனைந்த புள்ளிகள் பெரிதாகி பழுப்பு நிறமாக மாறலாம். இதேபோன்ற அறிகுறிகளுக்கு வேறு காரணங்களும் இருக்கலாம்.",
        "bacterial_treatment": "கடுமையாகப் பாதிக்கப்பட்ட இலைகளை அகற்றி பாதுகாப்பாக அழிக்கவும். மேலிருந்து நீர் தெளிப்பதையும் இலைகள் நீண்ட நேரம் ஈரமாக இருப்பதையும் தவிர்க்கவும். பதிவு செய்யப்பட்ட பயிர்-குறிப்பிட்ட மருந்தைத் தேர்வு செய்வதற்கு முன் நோயை உறுதி செய்யவும்.",
        "bacterial_traditional": "வேப்பம் சார்ந்த தயாரிப்புகள் சில பூச்சிகளைக் கட்டுப்படுத்த உதவலாம்; ஆனால் பாக்டீரியா தாவர நோய்க்கான நிரூபிக்கப்பட்ட மருந்து அல்ல.",
        "fungal_title": "பூஞ்சை நோய் இருக்கலாம்",
        "fungal_symptoms": "பூஞ்சை நோய்களில் இலைப்புள்ளி, தூள் போன்ற படலம், துரு நிறத் துகள்கள் அல்லது கருகல் காணப்படலாம்.",
        "fungal_treatment": "பாதிக்கப்பட்ட பகுதிகளை அகற்றி, கருவிகளைச் சுத்தம் செய்து, காற்றோட்டத்தை மேம்படுத்தவும். இலைகள் நீண்ட நேரம் ஈரமாக இருப்பதைத் தவிர்க்கவும். பூஞ்சைக்கொல்லியைத் தேர்வு செய்வதற்கு முன் உள்ளூர் நிபுணரிடம் நோயை உறுதி செய்யவும்.",
        "fungal_traditional": "வேப்பம் சார்ந்த முறைகள் சில பூச்சிகளுக்கு உதவலாம்; அவை பூஞ்சை நோய்க்கான நிரூபிக்கப்பட்ட சிகிச்சைக்கு மாற்றாகாது.",
        "general_title": "வயலில் உறுதிப்படுத்த வேண்டும்",
        "general_symptoms": "AI கணிப்பு ஒரு குறிப்பு மட்டுமே. ஊட்டச்சத்து குறைபாடு, பூச்சி, வானிலை மற்றும் ரசாயன அழுத்தம் போன்றவையும் இதேபோன்ற அறிகுறிகளை ஏற்படுத்தலாம்.",
        "general_treatment": "பயிரின் வயது, அறிகுறி தொடங்கிய நாள், பரவியுள்ள அளவு ஆகியவற்றைப் பதிவு செய்யவும். மருந்து பயன்படுத்துவதற்கு முன் KVK அல்லது வேளாண் அலுவலரிடம் ஆலோசிக்கவும்.",
        "general_traditional": "பாரம்பரிய முறைகள் பயிர் மற்றும் பகுதியைப் பொறுத்து மாறுபடும். நிரூபிக்கப்படாத வீட்டுக் கலவைகளை பெரிய அளவில் தெளிக்க வேண்டாம்.",
        "irrigate_rain": "மழை பெய்துள்ளது அல்லது பெய்ய வாய்ப்பு உள்ளது. நீர் பாய்ச்சுவதற்கு முன் மண் ஈரத்தைச் சரிபார்த்து, நீர் தேங்குவதைத் தவிர்க்கவும்.",
        "irrigate_hot": "வெப்பமும் வறட்சியும் அதிகம். காலையில் மண் ஈரத்தைச் சரிபார்த்து, பொருத்தமான இடங்களில் மூடாக்கு பயன்படுத்தவும்.",
        "irrigate_normal": "ஒரே அட்டவணையைப் பின்பற்றாமல், பயிரின் வளர்ச்சி நிலை மற்றும் மண் ஈரத்தைப் பார்த்து நீர்ப்பாசனம் செய்யவும்.",
        "footer": "கல்வி மற்றும் முடிவெடுப்பு உதவிக்கான முன்மாதிரி. AI முடிவு வேளாண் நிபுணரின் ஆலோசனைக்கு மாற்றாகாது."
    }
}

if "language" not in st.session_state:
    st.session_state.language = "Tamil"

lang = st.sidebar.radio(
    "Language / மொழி",
    ["Tamil", "English"],
    index=0 if st.session_state.language == "Tamil" else 1,
    format_func=lambda value: "தமிழ்" if value == "Tamil" else "English"
)
st.session_state.language = lang
T = TEXT[lang]
def tr(key):
    return T[key]

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Noto+Sans+Tamil:wght@400;500;600;700&display=swap');
html, body, [class*="css"] {font-family:'DM Sans','Noto Sans Tamil',sans-serif}
.stApp {background:linear-gradient(135deg,#f3faf2,#edf6ed 55%,#f8fbf5)}
.hero {padding:28px 30px;border-radius:24px;background:linear-gradient(115deg,#103b29,#27804e);color:white;margin-bottom:18px}
.hero h1 {font-size:2.2rem;margin:5px 0;font-weight:800}
.hero p {margin:0;opacity:.9}
.panel {background:white;border:1px solid #dfebdf;border-radius:18px;padding:18px 20px;margin:10px 0;box-shadow:0 6px 20px #173c2510}
.kpi {font-size:1.8rem;font-weight:800;color:#17643a}
.muted {color:#607568;font-size:.88rem}
</style>
""", unsafe_allow_html=True)

st.markdown(
    f"<div class='hero'><div>🌾 AI • SMART FARMING • தமிழ்</div>"
    f"<h1>🌿 {tr('app_title')}</h1><p>{tr('tagline')}</p></div>",
    unsafe_allow_html=True
)

MODEL_ID = "linkanjarad/mobilenet_v2_1.0_224-plant-disease-identification"

@st.cache_resource
def load_model():
    device = 0 if torch.cuda.is_available() else -1
    return pipeline("image-classification", model=MODEL_ID, device=device)

def lookup_weather(place):
    geo = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={"name": place, "count": 1, "language": "en", "format": "json"},
        timeout=20
    )
    geo.raise_for_status()
    matches = geo.json().get("results", [])
    if not matches:
        return None
    location = matches[0]
    forecast = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": location["latitude"],
            "longitude": location["longitude"],
            "current": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m",
            "daily": "temperature_2m_max,temperature_2m_min,precipitation_probability_max,precipitation_sum",
            "timezone": "auto",
            "forecast_days": 5
        },
        timeout=20
    )
    forecast.raise_for_status()
    return location, forecast.json()

def advice_keys(label):
    label = label.lower()
    if "healthy" in label:
        return "healthy_title", "healthy_symptoms", "healthy_treatment", "healthy_traditional"
    if any(term in label for term in ("bacterial", "spot")):
        return "bacterial_title", "bacterial_symptoms", "bacterial_treatment", "bacterial_traditional"
    if any(term in label for term in ("mildew", "rust", "blight", "mold", "fung")):
        return "fungal_title", "fungal_symptoms", "fungal_treatment", "fungal_traditional"
    return "general_title", "general_symptoms", "general_treatment", "general_traditional"

if "history" not in st.session_state:
    st.session_state.history = []
if "report" not in st.session_state:
    st.session_state.report = None

tab_diagnose, tab_weather, tab_history, tab_guide = st.tabs([
    tr("tab_diagnose"), tr("tab_weather"), tr("tab_history"), tr("tab_guide")
])

with tab_diagnose:
    left, right = st.columns(2)
    with left:
        st.subheader(tr("tab_diagnose"))
        crop = st.selectbox(tr("crop"), ["Rice", "Tomato", "Chilli", "Potato", "Cotton", "Brinjal", "Groundnut", "Other"])
        upload = st.file_uploader(tr("upload"), type=["jpg", "jpeg", "png", "webp"])
        st.caption(tr("photo_tip"))
        if upload:
            image = Image.open(upload).convert("RGB")
            st.image(image, use_container_width=True)
            if st.button(tr("analyse"), type="primary", use_container_width=True):
                try:
                    with st.spinner(tr("loading")):
                        predictions = load_model()(image, top_k=3)
                    keys = advice_keys(predictions[0]["label"])
                    report = {
                        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                        "crop": crop,
                        "label": predictions[0]["label"],
                        "score": round(predictions[0]["score"] * 100, 1),
                        "predictions": predictions,
                        "keys": keys
                    }
                    st.session_state.report = report
                    st.session_state.history.insert(0, {
                        tr("date"): report["date"],
                        tr("crop"): crop,
                        tr("prediction"): report["label"],
                        tr("confidence"): report["score"]
                    })
                except Exception:
                    st.error(tr("model_error"))

    with right:
        st.subheader(tr("report"))
        if st.session_state.report:
            report = st.session_state.report
            title_key, symptoms_key, treatment_key, traditional_key = report["keys"]
            st.markdown(
                f"<div class='panel'><div class='muted'>{report['date']} · {report['crop']}</div>"
                f"<div class='kpi'>{tr(title_key)}</div>"
                f"{tr('confidence')}: <b>{report['score']}%</b><br>"
                f"<span class='muted'>Model label: {report['label'].replace('___', ' — ').replace('_', ' ')}</span></div>",
                unsafe_allow_html=True
            )
            st.warning(tr("warning"))
            st.markdown("**" + tr("symptoms") + "**")
            st.write(tr(symptoms_key))
            st.markdown("**" + tr("treatment") + "**")
            st.write(tr(treatment_key))
            st.markdown("**🌿 " + tr("traditional") + "**")
            st.write(tr(traditional_key))
            with st.expander(tr("other_predictions")):
                for prediction in report["predictions"][1:]:
                    st.write(
                        f"{prediction['label'].replace('___', ' — ').replace('_', ' ')}"
                        f" — {prediction['score'] * 100:.1f}%"
                    )
        else:
            st.info(tr("waiting"))

with tab_weather:
    st.subheader(tr("tab_weather"))
    place = st.text_input(tr("location"), "Coimbatore, Tamil Nadu")
    if st.button(tr("get_weather")):
        try:
            weather_data = lookup_weather(place)
            if weather_data:
                st.session_state.weather_data = weather_data
            else:
                st.warning(tr("not_found"))
        except requests.RequestException:
            st.error(tr("weather_error"))

    if "weather_data" in st.session_state:
        location, weather = st.session_state.weather_data
        current = weather["current"]
        daily = weather["daily"]
        st.markdown(
            f"<div class='panel'><div class='muted'>📍 {location['name']}, "
            f"{location.get('admin1', '')}, {location.get('country', '')}</div>"
            f"<div class='kpi'>☀️ {current['temperature_2m']} °C</div>"
            f"{tr('humidity')}: {current['relative_humidity_2m']}% · "
            f"{tr('rain')}: {current['precipitation']} mm · "
            f"{tr('wind')}: {current['wind_speed_10m']} km/h</div>",
            unsafe_allow_html=True
        )
        st.markdown("### " + tr("forecast"))
        forecast_rows = []
        for index in range(5):
            forecast_rows.append({
                tr("date"): daily["time"][index],
                tr("max") + " °C": daily["temperature_2m_max"][index],
                tr("min") + " °C": daily["temperature_2m_min"][index],
                tr("rain_chance") + " %": daily["precipitation_probability_max"][index],
                tr("rain_mm"): daily["precipitation_sum"][index]
            })
        st.dataframe(pd.DataFrame(forecast_rows), use_container_width=True, hide_index=True)

        rain = daily["precipitation_sum"][0]
        temperature = current["temperature_2m"]
        humidity = current["relative_humidity_2m"]
        irrigation_key = (
            "irrigate_rain" if rain >= 5
            else "irrigate_hot" if temperature >= 34 and humidity < 45
            else "irrigate_normal"
        )
        st.markdown("**💧 " + tr("irrigation") + "**")
        st.write(tr(irrigation_key))
        st.caption(tr("weather_note"))

with tab_history:
    st.subheader(tr("tab_history"))
    if st.session_state.history:
        history_df = pd.DataFrame(st.session_state.history)
        st.dataframe(history_df, use_container_width=True, hide_index=True)
        st.download_button(
            tr("download"),
            history_df.to_csv(index=False).encode("utf-8-sig"),
            "plant_health_history.csv",
            "text/csv"
        )
        if st.button(tr("clear")):
            st.session_state.history = []
            st.rerun()
    else:
        st.info(tr("history_empty"))

with tab_guide:
    st.subheader(tr("tab_guide"))
    st.markdown("### 🌱 " + tr("crop_guide"))
    st.write(tr("crop_guide_text"))
    st.markdown("### 🧪 " + tr("fertilizer"))
    st.write(tr("fertilizer_text"))
    st.markdown("### 🎙️ " + tr("voice"))
    st.write(tr("voice_text"))
    st.markdown("### ⚠️ " + tr("expert"))
    st.info(tr("expert"))

st.divider()
st.caption("🌾 " + tr("app_title") + " · " + tr("footer"))
