"""
SentiViz — Advanced Sentiment Analysis Web Dashboard
Flask backend for file upload, analysis, search, and export.
"""

import io
import os
import re
from collections import Counter

import pandas as pd
from flask import Flask, render_template, request, jsonify, send_file
from textblob import TextBlob

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 64 * 1024 * 1024  # 64 MB limit

os.makedirs('uploads', exist_ok=True)

# ── In-memory state ──────────────────────────────────────────
analyzed_data = None
original_filename = None

STOP_WORDS = {
    'i','me','my','myself','we','our','ours','ourselves','you','your','yours',
    'yourself','yourselves','he','him','his','himself','she','her','hers',
    'herself','it','its','itself','they','them','their','theirs','themselves',
    'what','which','who','whom','this','that','these','those','am','is','are',
    'was','were','be','been','being','have','has','had','having','do','does',
    'did','doing','a','an','the','and','but','if','or','because','as','until',
    'while','of','at','by','for','with','about','against','between','into',
    'through','during','before','after','above','below','to','from','up','down',
    'in','out','on','off','over','under','again','further','then','once','here',
    'there','when','where','why','how','all','both','each','few','more','most',
    'other','some','such','no','nor','not','only','own','same','so','than',
    'too','very','s','t','can','will','just','don','should','now','d','ll',
    'm','o','re','ve','y','ain','aren','couldn','didn','doesn','hadn','hasn',
    'haven','isn','ma','mightn','mustn','needn','shan','shouldn','wasn',
    'weren','won','wouldn','get','got','also','would','could','make','made',
}


def preprocess(text):
    text = str(text).lower()
    tokens = re.findall(r'\b[a-z]+\b', text)
    return [t for t in tokens if t not in STOP_WORDS and len(t) > 2]


def analyze_sentiment(text):
    text = str(text)
    blob = TextBlob(text)
    polarity = blob.sentiment.polarity
    subjectivity = blob.sentiment.subjectivity
    if polarity > 0.1:
        label = "Positive"
    elif polarity < -0.1:
        label = "Negative"
    else:
        label = "Neutral"
    return round(polarity, 4), round(subjectivity, 4), label


# ── Error handler for large files ────────────────────────────
@app.errorhandler(413)
def too_large(e):
    return jsonify({'error': 'File too large. Maximum size is 64MB.'}), 413


# ── Routes ───────────────────────────────────────────────────

@app.route('/')
def index():
    return render_template('index.html')


@app.route('/upload', methods=['POST'])
def upload():
    global analyzed_data, original_filename

    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400

        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        original_filename = file.filename
        ext = file.filename.rsplit('.', 1)[1].lower() if '.' in file.filename else ''

        if ext == 'csv':
            df = pd.read_csv(file)
        elif ext in ('xlsx', 'xls'):
            df = pd.read_excel(file)
        else:
            return jsonify({'error': 'Unsupported file type. Please upload CSV or Excel (.xlsx/.xls).'}), 400

        # Detect likely text columns
        text_cols = []
        for col in df.columns:
            if df[col].dtype == object:
                avg_len = df[col].astype(str).str.len().mean()
                if avg_len > 15:
                    text_cols.append(col)
        if not text_cols:
            text_cols = [c for c in df.columns if df[c].dtype == object]

        analyzed_data = df
        preview = df.head(5).fillna('').to_dict('records')

        return jsonify({
            'success': True,
            'filename': file.filename,
            'columns': list(df.columns),
            'text_columns': text_cols,
            'row_count': len(df),
            'col_count': len(df.columns),
            'preview': preview,
        })
    except Exception as e:
        return jsonify({'error': f'Error reading file: {str(e)}'}), 400


@app.route('/load-sample', methods=['POST'])
def load_sample():
    global analyzed_data, original_filename

    try:
        sample_path = 'customer_reviews.csv'
        if not os.path.exists(sample_path):
            return jsonify({'error': 'Sample file not found'}), 404

        df = pd.read_csv(sample_path)
        analyzed_data = df
        original_filename = 'customer_reviews.csv'

        text_cols = []
        for col in df.columns:
            if df[col].dtype == object:
                avg_len = df[col].astype(str).str.len().mean()
                if avg_len > 15:
                    text_cols.append(col)
        if not text_cols:
            text_cols = [c for c in df.columns if df[c].dtype == object]

        preview = df.head(5).fillna('').to_dict('records')

        return jsonify({
            'success': True,
            'filename': 'customer_reviews.csv',
            'columns': list(df.columns),
            'text_columns': text_cols,
            'row_count': len(df),
            'col_count': len(df.columns),
            'preview': preview,
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/analyze', methods=['POST'])
def analyze():
    global analyzed_data

    try:
        if analyzed_data is None:
            return jsonify({'error': 'No data loaded. Upload a file first.'}), 400

        payload = request.get_json()
        text_column = payload.get('text_column')

        if text_column not in analyzed_data.columns:
            return jsonify({'error': f'Column "{text_column}" not found.'}), 400

        df = analyzed_data.copy()

        # Sentiment analysis
        results = df[text_column].apply(lambda x: analyze_sentiment(str(x)))
        df['polarity'] = [r[0] for r in results]
        df['subjectivity'] = [r[1] for r in results]
        df['sentiment'] = [r[2] for r in results]
        df['tokens'] = df[text_column].apply(preprocess)

        # Counts
        counts = df['sentiment'].value_counts().to_dict()
        total = len(df)
        pos = counts.get('Positive', 0)
        neg = counts.get('Negative', 0)
        neu = counts.get('Neutral', 0)
        avg_pol = round(df['polarity'].mean(), 4)
        avg_sub = round(df['subjectivity'].mean(), 4)

        # Keywords
        pos_words = [w for ts in df[df['sentiment'] == 'Positive']['tokens'] for w in ts]
        neg_words = [w for ts in df[df['sentiment'] == 'Negative']['tokens'] for w in ts]
        all_words = [w for ts in df['tokens'] for w in ts]

        # Rating distribution
        rating_col = None
        for col in df.columns:
            if col.lower() in ('rating', 'score', 'stars', 'star'):
                rating_col = col
                break
        rating_dist = {}
        if rating_col:
            rating_dist = df[rating_col].value_counts().sort_index().to_dict()
            rating_dist = {str(k): int(v) for k, v in rating_dist.items()}

        # Category breakdown
        cat_col = None
        for col in df.columns:
            if col.lower() in ('product', 'category', 'brand', 'type', 'item', 'group', 'product_name'):
                cat_col = col
                break
        cat_breakdown = {}
        if cat_col:
            pivot = df.groupby([cat_col, 'sentiment']).size().unstack(fill_value=0)
            for idx in pivot.index:
                cat_breakdown[str(idx)] = {
                    'Positive': int(pivot.loc[idx].get('Positive', 0)),
                    'Negative': int(pivot.loc[idx].get('Negative', 0)),
                    'Neutral': int(pivot.loc[idx].get('Neutral', 0)),
                }

        table_df = df.drop(columns=['tokens'], errors='ignore')
        analyzed_data = df

        return jsonify({
            'success': True,
            'total': total,
            'counts': {'Positive': pos, 'Negative': neg, 'Neutral': neu},
            'avg_polarity': avg_pol,
            'avg_subjectivity': avg_sub,
            'max_polarity': round(df['polarity'].max(), 4),
            'min_polarity': round(df['polarity'].min(), 4),
            'satisfaction_rate': round(pos / total * 100, 1) if total else 0,
            'issue_rate': round(neg / total * 100, 1) if total else 0,
            'top_positive_keywords': Counter(pos_words).most_common(10),
            'top_negative_keywords': Counter(neg_words).most_common(10),
            'top_all_keywords': Counter(all_words).most_common(15),
            'polarity_values': df['polarity'].tolist(),
            'subjectivity_values': df['subjectivity'].tolist(),
            'category_col': cat_col,
            'category_breakdown': cat_breakdown,
            'rating_col': rating_col,
            'rating_distribution': rating_dist,
            'table_data': table_df.fillna('').to_dict('records'),
            'columns': list(table_df.columns),
            'text_column': text_column,
        })
    except Exception as e:
        return jsonify({'error': f'Analysis error: {str(e)}'}), 500


@app.route('/search', methods=['POST'])
def search():
    global analyzed_data
    try:
        if analyzed_data is None:
            return jsonify({'error': 'No data loaded'}), 400

        payload = request.get_json()
        query = payload.get('query', '').lower().strip()
        sentiment_filter = payload.get('sentiment_filter', 'all')

        df = analyzed_data.copy()

        if query:
            mask = df.apply(lambda row: any(query in str(v).lower() for v in row), axis=1)
            df = df[mask]

        if sentiment_filter != 'all' and 'sentiment' in df.columns:
            df = df[df['sentiment'] == sentiment_filter]

        table_df = df.drop(columns=['tokens'], errors='ignore')

        return jsonify({
            'results': table_df.fillna('').to_dict('records'),
            'count': len(df),
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/analyze-text', methods=['POST'])
def analyze_text():
    try:
        payload = request.get_json()
        text = payload.get('text', '')
        if not text.strip():
            return jsonify({'error': 'Empty text'}), 400

        polarity, subjectivity, label = analyze_sentiment(text)
        tokens = preprocess(text)

        return jsonify({
            'polarity': polarity,
            'subjectivity': subjectivity,
            'sentiment': label,
            'word_count': len(text.split()),
            'char_count': len(text),
            'tokens': tokens,
            'word_freq': Counter(tokens).most_common(10),
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/export')
def export():
    global analyzed_data
    try:
        if analyzed_data is None:
            return jsonify({'error': 'No data'}), 400

        export_df = analyzed_data.drop(columns=['tokens'], errors='ignore')
        buf = io.StringIO()
        export_df.to_csv(buf, index=False)
        buf.seek(0)

        return send_file(
            io.BytesIO(buf.getvalue().encode()),
            mimetype='text/csv',
            as_attachment=True,
            download_name='sentiment_results.csv',
        )
    except Exception as e:
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)
