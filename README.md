# 🍽️ Restaurant Recommender System

A smart app that suggests restaurants you'll love — based on your past ratings and what similar users enjoyed. Built using **Collaborative Filtering**, the same idea behind Netflix and Spotify recommendations.

---

## 💡 What Does It Do?

You tell the app which restaurants you've visited and how you'd rate them. The system then figures out:
- What other restaurants you'd probably enjoy
- Which users have similar taste to you
- Restaurants from cuisines you haven't tried but might love

---

## 🖥️ How to Run

**Step 1 — Install the required libraries**
```
pip install pandas numpy scikit-learn customtkinter
```

**Step 2 — Run the desktop app (recommended)**
```
python gui.py
```

**Or run the simple terminal version**
```
python app.py
```

---

## 📁 Files in This Project

```
RestaurantRecommenderSystem/
│
├── gui.py              → The desktop window app
├── app.py              → The terminal/text version
├── requirements.txt    → List of libraries needed
│
├── core/
│   └── cf_engine.py    → The recommendation brain (CF algorithm)
│
└── data/
    └── dataset.py      → 50 restaurants + 15 users + their ratings
```

---

## 🎯 What You Can Do in the App

- **Rate a Restaurant** — Search by name, city, or cuisine. Pick one and give it a 1–5 star rating
- **Get Recommendations** — The app predicts which unvisited restaurants you'd enjoy
- **View History** — See all restaurants you've rated so far
- **Find Similar** — Pick a restaurant you loved and find others like it
- **Browse All** — Explore all 50 restaurants with filters for price, city, and cuisine

---

## 🧠 How the Recommendation Works (Simple Version)

1. Everyone's ratings are stored in a big table (like a spreadsheet)
2. The app finds other users whose ratings are similar to yours
3. It looks at what those similar users liked that you haven't tried yet
4. It predicts how much you'd enjoy those restaurants and ranks them
5. You get a personalised list with a predicted star rating for each

This approach is called **Collaborative Filtering** — "collaborative" because it uses the wisdom of many users together.

---

## 📊 What's Inside the Dataset

| Thing | Count |
|---|---|
| Restaurants | 50 |
| Cuisines | 22 (Indian, Italian, Japanese, Chinese, Korean, Mexican, and more) |
| Cities | 11 (Delhi, Mumbai, Bangalore, Chandigarh, Chennai, Hyderabad, and more) |
| Pre-loaded Users | 15 |
| Pre-loaded Ratings | 515+ |
| Price Range | Rs. 120 – Rs. 1,500 per person |

---

## 🛠️ Libraries Used

| Library | What It Does |
|---|---|
| Python | Main programming language |
| Pandas | Manages the ratings table |
| NumPy | Does the maths |
| Scikit-learn | Calculates similarity between users |
| customtkinter | Makes the desktop window look nice |

---

## 💬 Simple Explanation for Interviews

> "I built a system where users rate restaurants they've visited. The app then finds other users with similar tastes using cosine similarity, and predicts ratings for restaurants the current user hasn't tried yet. The top predictions become the recommendations. I also added cross-cuisine suggestions so users can discover new food types they might enjoy."

---

## 🔮 What Could Be Added Next

- Save ratings to a database so they don't reset
- Add a web version using Flask
- Let users add their own restaurants
- Show charts of your food preferences

---

*Made by Daksh Chauhan — B.E. Computer Science & Engineering, Chandigarh University*
