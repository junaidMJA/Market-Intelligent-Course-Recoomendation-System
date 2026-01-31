# 🧠 Market-Driven AI Recommendation System

> **Bridging the gap between student skills and real-time market demand.** 🚀

![Project Banner](https://img.shields.io/badge/Status-Active-success?style=for-the-badge) ![Python](https://img.shields.io/badge/Python-3.9%2B-blue?style=for-the-badge) ![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)

## 🌟 Overview

This isn't just another recommendation system. While traditional LMS platforms suggest courses based on "what others liked," our **Market Intelligence Engine** analyzes **millions of real-time job postings** to tell you *exactly* what skills employers are hiring for right now.

We combine **historical data (886k+ job posts)** with **live market trends** to ensure students aren't just learning—they're becoming employable.

## ✨ Key Features

-   **📈 Market-First Recommendations**: Suggestions backed by real salary data, job counts, and growth trends.
-   **🧠 Hybrid Intelligence**: Combines **Collaborative Filtering**, **Content-Based Filtering**, and **LLM Reasoning**.
-   **🤖 AI-Powered Insights**: GPT-4o-mini explains *why* a course is recommended (e.g., *"React demand grew 300% this quarter"*).
-   **📊 Dynamic Trend Visualization**: See the trajectory of skill demand over the last 4 months.
-   **🛡️ Smart Validation**: LLM filters prevent nonsensical recommendations (no "WordPress" for Cybersecurity majors!).
-   **🕵️ Unmet Demand Tracking**: Automatically identifies market skills not covered by your current course catalog.

## 🛠️ Tech Stack

| Domain | Technologies |
| :--- | :--- |
| **Core** | Python 3, FastAPI, Pydantic |
| **ML & AI** | Scikit-learn, Pandas, OpenAI (Embeddings + GPT-4o) |
| **Data** | PostgreSQL, Supabase, Kaggle Datasets |
| **Infrastructure** | Docker, Google Cloud Run |

## 🚀 Getting Started

### Prerequisites

-   Python 3.9+
-   PostgreSQL Database
-   OpenAI API Key

### Installation

1.  **Clone the repository**
    ```bash
    git clone https://github.com/yourusername/recommendation-system.git
    cd recommendation-system
    ```

2.  **Set up the environment**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    pip install -r requirements.txt
    ```

3.  **Configure Environment Variables**
    Create a `.env` file based on `.env.example`:
    ```ini
    DATABASE_URL=postgresql://user:pass@localhost:5432/db
    OPENAI_API_KEY=sk-...
    ```

4.  **Run the Engine**
    ```bash
    python market_engine_scheduler.py
    ```

## 📊 How It Works

1.  **Ingest**: The system pulls job data from Upwork/LinkedIn datasets.
2.  **Analyze**: Regex & LLMs extract key skills and compute demand scores.
3.  **Match**: Student profiles are matched against high-demand skills using semantic search.
4.  **Reason**: The AI generates a personalized explanation for every recommendation.

---

<p align="center">
  Made with ❤️ for the Future of Education
</p>
