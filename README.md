# Food Demand & Inventory Analytics for UMKM F&B

## Project Overview

Food Demand & Inventory Analytics is an Enterprise Data System (EDS) project designed to analyze food demand, promotional activities, pricing, recipe ingredients, and nutritional information to support data-driven decision-making for small and medium-sized food and beverage businesses (UMKM F&B).

This project integrates datasets from different sources and formats, processes them through an ETL pipeline, stores the results in PostgreSQL, and performs distributed data analysis using Apache Spark. The analytical results are presented through an interactive dashboard built with Streamlit and Plotly.

## Objectives

- Analyze food demand patterns based on time, fulfillment center, meal category, and cuisine.
- Examine associations between promotions, discounts, and food demand.
- Identify frequently used ingredients in Food.com recipes.
- Analyze nutritional composition using USDA Foundation Foods data.
- Present analytical results through an interactive dashboard.

## Data Sources

| Dataset | Format | Description |
|---|---|---|
| Food Demand Forecasting | CSV | Food demand, meal, and fulfillment center information |
| Food.com Recipes and User Interactions | TXT / CSV | Recipe names, descriptions, ingredients, and cooking steps |
| USDA Foundation Foods | JSON | Food descriptions and nutritional composition |

## System Architecture

The system follows an ETL and analytics architecture:

1. **Data Sources:** Collects data from Food Demand Forecasting, Food.com, and USDA.
2. **ETL Processing:** Python scripts perform extraction, transformation, validation, and loading.
3. **Database:** PostgreSQL stores staging, cleaned, and data warehouse tables.
4. **Data Analytics:** Apache Spark and PySpark process analytical queries.
5. **Dashboard:** Streamlit and Plotly display interactive analytical visualizations.

## Technologies
- Python
- PostgreSQL
- Apache Spark / PySpark
- Streamlit
- Plotly
- JDBC
- Git and GitHub

## Project Structure
```text
Food_Analytics/
├── analytics/       # PySpark analytical scripts
├── config/          # Database configuration
├── dashboard/       # Streamlit dashboard
├── jars/            # PostgreSQL JDBC driver
├── scripts/         # ETL scripts
├── sql/             # SQL database and warehouse scripts
├── test_spark.py    # Spark testing
├── test_postgres_spark.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Dashboard Features

The dashboard consists of four main sections:
1. **Ringkasan:** Overview of food demand and analytical indicators.
2. **Analisis Permintaan:** Demand analysis by week, category, cuisine, and fulfillment center.
3. **Promosi & Harga:** Analysis of promotions, discounts, and food demand.
4. **Resep & Nutrisi:** Ingredient frequency and nutritional composition analysis.

## Installation and Setup

### 1. Clone the repository
```bash
git clone https://github.com/USERNAME/food-demand-inventory-analytics.git
cd food-demand-inventory-analytics
```

### 2. Create a virtual environment
```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
Copy `.env.example` to `.env` and update the PostgreSQL connection settings:

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=food_analytics
DB_USER=postgres
DB_PASSWORD=your_password_here
```

Use your own PostgreSQL password in the local `.env` file. Do not upload `.env` to GitHub.

### 5. Prepare the database
Create the `food_analytics` database in PostgreSQL and execute the SQL scripts in the appropriate order.

### 6. Run the dashboard
```bash
python -m streamlit run dashboard/app.py
```

## Project Limitations
- The project focuses on descriptive and associational analytics, not demand forecasting.
- Food.com recipe data and Food Demand Forecasting data do not have a shared key for direct integration.
- Ingredient frequency represents the number of recipe occurrences, not ingredient quantities or weights.
- USDA nutritional information represents food composition and is not a direct measurement of recipe ingredient requirements.
- Observed associations between promotions and demand do not establish causation.

## Author
Developed as an Enterprise Data System (EDS) final project.