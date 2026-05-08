# 📊 SentiViz — Advanced Sentiment Analysis Web Dashboard

## 📌 Overview
**SentiViz** is a comprehensive Sentiment Analysis web application designed to analyze text data from uploaded CSV or Excel files. It processes textual data (like customer reviews), performs sentiment analysis, and visualizes the results on an interactive dashboard.

The application uses **Flask** for the backend and provides a seamless, modern UI to explore and interpret text data efficiently.

---

## ✨ Features
- **File Upload:** Upload CSV or Excel files directly through the UI.
- **Sample Data Integration:** Load a sample dataset to test the tool instantly.
- **Automated Text Detection:** Automatically identifies text columns suitable for analysis.
- **Comprehensive Sentiment Analysis:** Calculates polarity, subjectivity, and categorizes sentiment into Positive, Negative, or Neutral using **TextBlob**.
- **Data Exploration:** Search and filter the analyzed results easily.
- **Visual Dashboard:** Interactive charts (if configured) summarizing sentiment distribution, rating distributions, category breakdowns, and more.
- **Keyword Extraction:** Identifies the top positive and negative keywords.
- **Export Results:** Export the fully analyzed dataset back to CSV format.
- **Single Text Analyzer:** Quickly analyze individual text snippets directly from the UI.

---

## 🗂️ Project Structure
```
sentiment_analysis_project/
├── app.py                      ← Main Flask application
├── requirements.txt            ← Required Python libraries
├── README.md                   ← Project documentation
├── customer_reviews.csv        ← Sample dataset
├── templates/
│   └── index.html              ← Main HTML file for the dashboard
├── static/
│   ├── css/
│   │   └── style.css           ← Stylesheets
│   └── js/
│       └── app.js              ← Frontend interactions and API calls
└── uploads/                    ← Directory for temporarily uploaded files
```

---

## 🔧 Setup & Installation

### 1. Prerequisites
Ensure you have Python 3.7+ installed.

### 2. Clone the Repository
```bash
git clone https://github.com/samarth3394/Sentiment-Analysis-.git
cd Sentiment-Analysis-
```

### 3. Create a Virtual Environment (Recommended)
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows use: .venv\Scripts\activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Run the Application
```bash
python app.py
```

### 6. Access the Dashboard
Open your web browser and navigate to:  
**http://127.0.0.1:5000**

---

## 📦 Tech Stack

- **Backend:** Flask, Python, Pandas
- **NLP & Analysis:** TextBlob, NLTK (optional dependencies), Regex
- **Frontend:** HTML5, CSS3 (Custom Design), JavaScript

---

## 🔍 How Sentiment is Classified

The application uses **TextBlob polarity scores** (ranging from -1.0 to +1.0):

```
Polarity > 0.1   → Positive 😊
Polarity < -0.1  → Negative 😞
Otherwise        → Neutral  😐
```

Stopwords are automatically removed before keyword extraction to ensure high-quality insights.
