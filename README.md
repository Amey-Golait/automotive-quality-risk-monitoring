
# Automotive Quality & Risk Monitoring System

An end-to-end data analytics project that monitors automotive production quality, vehicle inspection failures, supplier quality, component defects, and warranty costs through an interactive dashboard.

## Project Overview

The Automotive Quality & Risk Monitoring System analyzes simulated automotive manufacturing data to identify quality issues and highlight areas that may require investigation.

The project uses Python for data generation and analysis, SQL for database querying, and Streamlit with Plotly for interactive dashboard development.

## Business Problems Addressed

- Which manufacturing plant has the highest vehicle failure rate?
- Which vehicle model experiences the most inspection failures?
- Which components have the highest number of recorded defects?
- Which suppliers have a higher share of severe defects?
- How do vehicle failure rates change over time?
- What is the overall warranty claim cost?

## Dashboard Features

### 1. Executive Overview
- Total vehicles and failed vehicles
- Overall failure rate
- Total warranty cost
- Quality risk classification
- Highest-risk plant and vehicle model
- Monthly production quality trend

### 2. Plant & Model Analysis
- Plant-wise failure rate comparison
- Vehicle model failure rate analysis
- Production volume comparison
- Risk classification indicators

### 3. Supplier & Component Quality
- Component-wise defect analysis
- Supplier defect summaries
- High and critical defect monitoring
- Supplier risk classification

### 4. Warranty Analysis
- Warranty claim cost analysis
- Claim status distribution
- Warranty trends and comparisons

### 5. Data Explorer
- Explore project datasets
- Apply data filters
- View records
- Download filtered data as CSV

## Dashboard Screenshots

### Executive Overview
![Executive Overview](reports/screenshots/executive_overview.png)

### Plant & Model Analysis
![Plant & Model Analysis](reports/screenshots/plant_model_analysis.png)

### Supplier & Component Quality
![Supplier & Component Quality](reports/screenshots/supplier_quality.png)

### Warranty Analysis
![Warranty Analysis](reports/screenshots/warranty_analysis.png)

### Data Explorer
![Data Explorer](reports/screenshots/data_explorer.png)

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Data processing and analysis |
| Pandas | Data manipulation |
| NumPy | Synthetic data generation |
| Matplotlib & Seaborn | Exploratory data visualization |
| SQLite | Data storage |
| SQL | Data analysis and querying |
| Streamlit | Interactive dashboard |
| Plotly | Interactive charts |
| Git & GitHub | Version control |

## Project Structure

```text
automotive-quality-risk-monitoring/
│
├── data/
│   ├── raw/
│   └── processed/
│
├── dashboards/
│   ├── app.py
│   ├── shared.py
│   └── pages/
│
├── notebooks/
├── reports/
├── sql/
├── src/
│
├── .gitignore
├── requirements.txt
└── README.md
```

## How to Run the Project Locally

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd automotive-quality-risk-monitoring
```

### 2. Create a virtual environment

```bash
python3 -m venv venv
```

### 3. Activate the environment

For macOS/Linux:

```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Generate project datasets

```bash
python src/generate_data.py
```

### 6. Launch the dashboard

```bash
python -m streamlit run dashboards/Executive_Overview.py
```

## Risk Classification

The dashboard uses project-defined thresholds to categorize vehicle failure rates:

- Low Risk: Below 8%
- Medium Risk: 8% to below 12%
- High Risk: 12% or above

These thresholds are for demonstration purposes and are not official automotive industry standards.

## Important Data Note

All datasets used in this project are synthetically generated for educational and portfolio purposes.

The results do not represent actual automotive manufacturer performance or real supplier quality assessments.

Supplier defect counts and severity distributions should not be interpreted as proof of supplier fault. A fair supplier defect-rate comparison would require component installation or procurement-volume data.

## Future Improvements

- Integration with real manufacturing datasets
- Predictive quality analytics
- Automated quality alerts
- More advanced supplier performance monitoring
- Cloud deployment and scheduled data refresh

## Author

**Amey Golait**

GitHub: https://github.com/Amey-Golait

