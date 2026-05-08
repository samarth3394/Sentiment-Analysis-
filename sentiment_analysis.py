"""
=============================================================
  SENTIMENT ANALYSIS ON CUSTOMER REVIEWS
  Text Mining Practical - Mini Project
=============================================================
  Steps:
    1. Collect Data       - CSV file with customer reviews
    2. Load Data          - pandas import
    3. Preprocess Text    - lowercase, tokenize, remove stopwords
    4. Sentiment Analysis - TextBlob polarity scoring
    5. Analyze Results    - Count positive/negative/neutral
    6. Interpretation     - Insights & visualizations
=============================================================
"""

import re
import os
import warnings
import pandas as pd
import matplotlib.pyplot as plt
from textblob import TextBlob
from collections import Counter

warnings.filterwarnings("ignore")

# ── Built-in English stopwords (no internet/download needed) ──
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

print("\n" + "="*60)
print("   SENTIMENT ANALYSIS - CUSTOMER REVIEWS")
print("="*60)
print("\n[SETUP] Libraries loaded. Built-in stopwords ready.\n")


# ──────────────────────────────────────────────────────────────
# STEP 1 & 2 — COLLECT & LOAD DATA
# ──────────────────────────────────────────────────────────────
print("─"*60)
print("STEP 1 & 2: Loading Data")
print("─"*60)

df = pd.read_csv("customer_reviews.csv")
print(f"  Dataset loaded: {df.shape[0]} reviews, {df.shape[1]} columns")
print(f"  Columns: {list(df.columns)}")
print("\n  First 5 rows:")
print(df.head().to_string(index=False))


# ──────────────────────────────────────────────────────────────
# STEP 3 — PREPROCESS TEXT
# ──────────────────────────────────────────────────────────────
print("\n" + "─"*60)
print("STEP 3: Preprocessing Text")
print("─"*60)

def preprocess(text):
    """
    1. Convert to lowercase
    2. Tokenize using regex (word-boundary split, keep only alpha words)
    3. Remove stop words
    """
    text   = text.lower()                                       # 3a: lowercase
    tokens = re.findall(r'\b[a-z]+\b', text)                   # 3b: tokenize
    tokens = [t for t in tokens                                 # 3c: stop words
              if t not in STOP_WORDS and len(t) > 2]
    return tokens, " ".join(tokens)

df["tokens"], df["clean_text"] = zip(*df["review_text"].apply(preprocess))

print("  Converted to lowercase")
print("  Tokenized using regex word-boundary splitting")
print(f"  Removed stop words  ({len(STOP_WORDS)} words in list)")
print("\n  Sample preprocessed review:")
print(f"    Original : {df['review_text'].iloc[0]}")
print(f"    Cleaned  : {df['clean_text'].iloc[0]}")
print(f"    Tokens   : {df['tokens'].iloc[0]}")


# ──────────────────────────────────────────────────────────────
# STEP 4 — SENTIMENT ANALYSIS
# ──────────────────────────────────────────────────────────────
print("\n" + "─"*60)
print("STEP 4: Applying Sentiment Analysis (TextBlob)")
print("─"*60)

def get_sentiment(text):
    """Return (polarity_score, label) using TextBlob."""
    polarity = TextBlob(text).sentiment.polarity
    if   polarity >  0.1: label = "Positive"
    elif polarity < -0.1: label = "Negative"
    else:                 label = "Neutral"
    return round(polarity, 4), label

df["polarity"], df["sentiment"] = zip(*df["review_text"].apply(get_sentiment))

print("  TextBlob polarity scored for all reviews")
print("  Labels:  Positive (>0.1)  |  Neutral (-0.1..0.1)  |  Negative (<-0.1)")
print("\n  First 6 reviews:")
for _, row in df.head(6).iterrows():
    print(f"    [{row['sentiment']:8}] ({row['polarity']:+.4f})  "
          f"{row['review_text'][:65]}...")


# ──────────────────────────────────────────────────────────────
# STEP 5 — ANALYZE RESULTS
# ──────────────────────────────────────────────────────────────
print("\n" + "─"*60)
print("STEP 5: Analyzing Results")
print("─"*60)

counts    = df["sentiment"].value_counts()
total     = len(df)
pos_count = counts.get("Positive", 0)
neg_count = counts.get("Negative", 0)
neu_count = counts.get("Neutral",  0)

print(f"\n  Total Reviews : {total}")
print(f"  Positive      : {pos_count}  ({pos_count/total*100:.1f}%)")
print(f"  Negative      : {neg_count}  ({neg_count/total*100:.1f}%)")
print(f"  Neutral       : {neu_count}  ({neu_count/total*100:.1f}%)")

pivot = df.groupby(["product", "sentiment"]).size().unstack(fill_value=0)
print("\n  Sentiment by Product:")
print(pivot.to_string())


# ──────────────────────────────────────────────────────────────
# STEP 6 — INTERPRETATION
# ──────────────────────────────────────────────────────────────
print("\n" + "─"*60)
print("STEP 6: Interpretation & Insights")
print("─"*60)

avg_pol = df["polarity"].mean()
top_pos = df[df["sentiment"] == "Positive"].nlargest(3,  "polarity")
top_neg = df[df["sentiment"] == "Negative"].nsmallest(3, "polarity")

print(f"\n  Average Polarity Score : {avg_pol:+.4f}")
print("\n  Top 3 Most Positive Reviews:")
for _, row in top_pos.iterrows():
    print(f"     [{row['product']}] ({row['polarity']:+.4f})  "
          f"{row['review_text'][:70]}...")

print("\n  Top 3 Most Negative Reviews:")
for _, row in top_neg.iterrows():
    print(f"     [{row['product']}] ({row['polarity']:+.4f})  "
          f"{row['review_text'][:70]}...")

pos_words   = [w for ts in df[df["sentiment"]=="Positive"]["tokens"] for w in ts]
neg_words   = [w for ts in df[df["sentiment"]=="Negative"]["tokens"] for w in ts]
top_pos_kw  = Counter(pos_words).most_common(8)
top_neg_kw  = Counter(neg_words).most_common(8)

print(f"\n  Top Positive Keywords : {[w for w,_ in top_pos_kw]}")
print(f"  Top Negative Keywords : {[w for w,_ in top_neg_kw]}")


# ──────────────────────────────────────────────────────────────
# VISUALIZATIONS
# ──────────────────────────────────────────────────────────────
print("\n" + "─"*60)
print("Generating Visualizations...")
print("─"*60)

os.makedirs("outputs", exist_ok=True)

C = {
    "Positive": "#2ECC71",
    "Negative": "#E74C3C",
    "Neutral":  "#95A5A6",
    "bg":       "#0F1117",
    "card":     "#1A1D27",
    "text":     "#EAEAEA",
    "accent":   "#6C63FF",
}

plt.rcParams.update({
    "font.family":      "monospace",
    "figure.facecolor": C["bg"],
    "axes.facecolor":   C["card"],
    "text.color":       C["text"],
    "axes.labelcolor":  C["text"],
    "xtick.color":      C["text"],
    "ytick.color":      C["text"],
    "axes.edgecolor":   "#2A2D3A",
    "grid.color":       "#2A2D3A",
    "grid.linestyle":   "--",
    "grid.alpha":       0.5,
})

# ── Figure 1 : 2×2 Dashboard ─────────────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.patch.set_facecolor(C["bg"])
fig.suptitle("CUSTOMER REVIEW SENTIMENT ANALYSIS",
             fontsize=18, fontweight="bold", color=C["text"], y=0.98)

# 1a  Pie
ax = axes[0, 0]
ax.pie(counts.values,
       labels=counts.index,
       colors=[C[s] for s in counts.index],
       autopct="%1.1f%%",
       startangle=140,
       wedgeprops=dict(edgecolor=C["bg"], linewidth=2),
       textprops=dict(color=C["text"], fontsize=11))
ax.set_title("Sentiment Distribution", color=C["accent"], fontsize=13, pad=12)

# 1b  Bar counts
ax = axes[0, 1]
bars = ax.bar(counts.index, counts.values,
              color=[C[s] for s in counts.index],
              edgecolor=C["bg"], linewidth=1.5, width=0.5)
for bar, val in zip(bars, counts.values):
    ax.text(bar.get_x() + bar.get_width()/2,
            bar.get_height() + 0.3,
            str(val), ha="center", va="bottom",
            fontweight="bold", color=C["text"])
ax.set_title("Review Count by Sentiment", color=C["accent"], fontsize=13)
ax.set_ylabel("Number of Reviews")
ax.grid(axis="y")
ax.set_ylim(0, max(counts.values) + 3)

# 1c  Polarity histogram
ax = axes[1, 0]
for label, color in [("Positive", C["Positive"]),
                     ("Negative", C["Negative"]),
                     ("Neutral",  C["Neutral"])]:
    sub = df[df["sentiment"] == label]["polarity"]
    if len(sub):
        ax.hist(sub, bins=6, color=color, alpha=0.8,
                label=label, edgecolor=C["bg"])
ax.axvline(0, color="white", linestyle="--", linewidth=1, alpha=0.5)
ax.set_title("Polarity Score Distribution", color=C["accent"], fontsize=13)
ax.set_xlabel("Polarity Score")
ax.set_ylabel("Frequency")
ax.legend(facecolor=C["card"], edgecolor="#444")
ax.grid(axis="y")

# 1d  Stacked bar per product
ax = axes[1, 1]
products = pivot.index.tolist()
pv = [pivot.loc[p].get("Positive", 0) for p in products]
nv = [pivot.loc[p].get("Negative", 0) for p in products]
uv = [pivot.loc[p].get("Neutral",  0) for p in products]
xr = list(range(len(products)))
ax.bar(xr, pv, color=C["Positive"], label="Positive", edgecolor=C["bg"])
ax.bar(xr, uv, bottom=pv, color=C["Neutral"], label="Neutral", edgecolor=C["bg"])
ax.bar(xr, nv, bottom=[p+u for p,u in zip(pv,uv)],
       color=C["Negative"], label="Negative", edgecolor=C["bg"])
ax.set_xticks(xr)
ax.set_xticklabels(products, rotation=45, ha="right", fontsize=9)
ax.set_title("Sentiment per Product", color=C["accent"], fontsize=13)
ax.set_ylabel("Number of Reviews")
ax.legend(facecolor=C["card"], edgecolor="#444")
ax.grid(axis="y")

plt.tight_layout(rect=[0, 0, 1, 0.96])
plt.savefig("outputs/dashboard.png", dpi=150, bbox_inches="tight",
            facecolor=C["bg"])
plt.close()
print("  outputs/dashboard.png  saved")

# ── Figure 2 : Keyword charts ────────────────────────────────
if top_pos_kw and top_neg_kw:
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5))
    fig.patch.set_facecolor(C["bg"])
    fig.suptitle("TOP KEYWORDS IN REVIEWS",
                 fontsize=16, fontweight="bold", color=C["text"], y=1.01)

    pos_w, pos_c = zip(*top_pos_kw)
    neg_w, neg_c = zip(*top_neg_kw)

    bars1 = ax1.barh(pos_w[::-1], pos_c[::-1],
                     color=C["Positive"], edgecolor=C["bg"], height=0.6)
    ax1.set_title("Top Positive Keywords", color=C["Positive"], fontsize=13)
    ax1.set_xlabel("Frequency")
    ax1.grid(axis="x")
    for bar, val in zip(bars1, pos_c[::-1]):
        ax1.text(val + 0.05, bar.get_y() + bar.get_height()/2,
                 str(val), va="center", color=C["text"], fontweight="bold")

    bars2 = ax2.barh(neg_w[::-1], neg_c[::-1],
                     color=C["Negative"], edgecolor=C["bg"], height=0.6)
    ax2.set_title("Top Negative Keywords", color=C["Negative"], fontsize=13)
    ax2.set_xlabel("Frequency")
    ax2.grid(axis="x")
    for bar, val in zip(bars2, neg_c[::-1]):
        ax2.text(val + 0.05, bar.get_y() + bar.get_height()/2,
                 str(val), va="center", color=C["text"], fontweight="bold")

    plt.tight_layout()
    plt.savefig("outputs/keywords.png", dpi=150, bbox_inches="tight",
                facecolor=C["bg"])
    plt.close()
    print("  outputs/keywords.png  saved")

# ── Save enriched CSV ─────────────────────────────────────────
df[["review_id","product","review_text","clean_text",
    "polarity","sentiment","rating"]].to_csv("outputs/results.csv", index=False)
print("  outputs/results.csv  saved")

# ── Summary report ────────────────────────────────────────────
sat = pos_count / total * 100
iss = neg_count / total * 100
ov  = "POSITIVE" if avg_pol > 0 else "NEGATIVE"

report = f"""
==============================================================
         SENTIMENT ANALYSIS — SUMMARY REPORT
==============================================================

DATASET OVERVIEW
  Total Reviews Analyzed   : {total}
  Products Covered         : {df['product'].nunique()}

SENTIMENT BREAKDOWN
  Positive Reviews         : {pos_count}  ({pos_count/total*100:.1f}%)
  Negative Reviews         : {neg_count}  ({neg_count/total*100:.1f}%)
  Neutral  Reviews         : {neu_count}  ({neu_count/total*100:.1f}%)

POLARITY METRICS
  Average Polarity Score   : {avg_pol:+.4f}
  Max (Most Positive)      : {df['polarity'].max():+.4f}
  Min (Most Negative)      : {df['polarity'].min():+.4f}

KEY INSIGHTS
  Customer Satisfaction Rate : {sat:.1f}%
  Customer Issue Rate        : {iss:.1f}%
  Overall Sentiment          : {ov}

TOP POSITIVE KEYWORDS : {", ".join(w for w,_ in top_pos_kw[:5])}
TOP NEGATIVE KEYWORDS : {", ".join(w for w,_ in top_neg_kw[:5])}

RECOMMENDATIONS
  * Focus quality control on products with high negative counts
  * Leverage positive keywords in marketing material
  * Address recurring complaints (durability, connectivity, performance)
  * Follow up on neutral reviews — they contain actionable mixed feedback

==============================================================
"""

print(report)
with open("outputs/summary_report.txt", "w") as f:
    f.write(report)
print("  outputs/summary_report.txt  saved")
print("\n  All done! Check the 'outputs/' folder.\n")
