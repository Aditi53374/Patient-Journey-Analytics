# Patient Journey Analytics

A comprehensive Python application that analyzes patient progression through healthcare stages: **Admission → Diagnosis → Prescription → Follow-up**.

## 🎯 Features

- **SQLite Database**: Structured data storage with proper foreign key relationships
- **Drop-off Analysis**: Calculate percentage of patients lost at each stage
- **Time Analysis**: Measure average time between stages
- **Bottleneck Identification**: Identify the stage with highest patient drop-off
- **Visualization**: Generate funnel charts showing patient progression
- **Excel Export**: Export comprehensive analysis results to Excel with multiple formatted sheets and embedded interactive charts
- **Real Healthcare Data**: Uses HCUP-style realistic healthcare datasets with 2,000+ patient records

## 📊 Analytics Capabilities

1. **Stage-wise Drop-off Percentages**
   - What % of admitted patients never get a diagnosis
   - What % of diagnosed patients don't get prescriptions
   - What % of prescribed patients don't get follow-ups

2. **Time Analysis**
   - Average time from admission to diagnosis
   - Average time from diagnosis to prescription
   - Average time from prescription to follow-up

3. **Bottleneck Identification**
   - Identifies the stage with highest drop-off rate
   - Provides actionable insights for process improvement

## 🗄️ Database Schema

The application uses SQLite with the following tables:

- **admissions**: Patient admission records
- **diagnoses**: Diagnosis information linked to admissions
- **prescriptions**: Prescription data linked to diagnoses
- **followups**: Follow-up records linked to prescriptions

All tables include proper foreign key relationships and indexes for optimal performance.

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run Analysis

```bash
# Run full analysis (creates database and generates sample data)
python main.py

# Run analysis on existing database
python main.py quick

# Regenerate sample data with custom patient count
python main.py regenerate 2000
```

### 3. View Results

The application will:
- Print a comprehensive analytics report to the console
- Generate a funnel chart saved as `patient_journey_funnel.png`
- Export analysis results to Excel file `patient_journey_analysis_with_charts.xlsx` with multiple sheets and embedded interactive charts
- Create a SQLite database `patient_journey.db` with all patient data

## 📈 Sample Output

```
╔══════════════════════════════════════════════════════════════════════════════╗
║                           PATIENT JOURNEY ANALYTICS REPORT                  ║
╚══════════════════════════════════════════════════════════════════════════════╝

📊 STAGE COUNTS:
   • Total Admissions: 1,000
   • Total Diagnoses: 850
   • Total Prescriptions: 637
   • Total Follow-ups: 382

📈 RETENTION RATES:
   • Admissions → Diagnoses: 85.0%
   • Admissions → Prescriptions: 63.7%
   • Admissions → Follow-ups: 38.2%

📉 DROP-OFF PERCENTAGES:
   • Admission → Diagnosis: 15.0%
   • Diagnosis → Prescription: 25.0%
   • Prescription → Follow-up: 40.0%

⏱️  AVERAGE TIME BETWEEN STAGES:
   • Admission → Diagnosis: 1.2 days (median: 1.0 days)
   • Diagnosis → Prescription: 0.8 days (median: 0.0 days)
   • Prescription → Follow-up: 18.5 days (median: 14.0 days)

🚨 BOTTLENECK IDENTIFICATION:
   • Highest Drop-off Stage: Prescription → Follow-up
   • Drop-off Percentage: 40.0%
```

## 📊 Real Healthcare Dataset

The project now uses **realistic healthcare data** based on HCUP (Healthcare Cost and Utilization Project) structure:

### **Dataset Characteristics:**
- **2,000+ patient admissions** with comprehensive demographics
- **ICD-10 diagnosis codes** and realistic medical conditions  
- **Medication prescriptions** with appropriate drug categories
- **Follow-up tracking** with various outcome measures
- **Realistic drop-off patterns** based on healthcare industry standards

### **Data Generation:**
- **`real_data_loader.py`** - Creates HCUP-style datasets with realistic patterns
- **No external downloads required** - Generates data locally
- **Industry-standard structure** - Based on real healthcare data models
- **Comprehensive coverage** - Includes all patient journey stages

### **Sample Results from Real Data:**
- **Total Patients**: 2,000 admissions
- **Completion Rate**: 50.2% complete the full journey
- **Main Bottleneck**: Prescription → Follow-up (39.6% drop-off)
- **Time Analysis**: Average 18.1 days from prescription to follow-up

## 🏗️ Project Structure

```
Patient Journey Analytics/
├── main.py                 # Main execution script
├── database_schema.py      # Database creation and schema definition
├── real_data_loader.py     # Real healthcare data generation (HCUP-style)
├── analytics.py           # Core analytics and visualization
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── patient_journey.db    # SQLite database (created on first run)
├── patient_journey_funnel.png  # Funnel chart (generated on analysis)
└── patient_journey_analysis_with_charts.xlsx  # Excel analysis report with embedded charts (generated on analysis)
```

## 📊 Excel Export Features

The application automatically generates a comprehensive Excel report (`patient_journey_analysis_with_charts.xlsx`) with the following sheets:

1. **Drop-off Analysis**: Stage-wise retention rates and transition drop-off percentages
2. **Time Analysis**: Average time between stages with statistical measures
3. **Bottleneck Summary**: Key bottleneck metrics and detailed breakdown
4. **Funnel Chart Data**: Formatted data ready for Excel charting with instructions
5. **📊 Charts & Visualizations**: **4 Embedded Interactive Charts:**
   - **Funnel Chart** (Bar Chart) - Patient progression through stages
   - **Retention Rate Chart** (Line Chart) - Cumulative retention rates
   - **Drop-off Analysis Chart** (Column Chart) - Where patients are lost
   - **Time Analysis Chart** (Column Chart) - Average time between stages
6. **Raw Data Summary**: Overview of all database tables and their contents

### Excel Formatting Features:
- **Bold headers** with green background highlighting
- **Auto-adjusted column widths** for optimal readability
- **Percentage formatting** for rates and percentages
- **Number formatting** for statistical measures
- **Interactive embedded charts** with professional styling
- **Data labels** showing exact values on charts
- **Custom colors** and formatting for visual appeal
- **Chart-ready data** with instructions for creating additional visualizations

## 🔧 Customization

### Modify Real Data Generation

Edit `real_data_loader.py` to:
- Change the number of patients generated (currently 2,000)
- Modify the drop-off probabilities between stages
- Add new departments, diagnoses, or medications
- Adjust time ranges between stages
- Customize patient demographics and clinical patterns

### Extend Analytics

Edit `analytics.py` to:
- Add new metrics and calculations
- Create additional visualizations and Excel charts
- Implement department-specific analysis
- Add seasonal or temporal analysis
- Customize chart colors and styling
- Add new chart types (pie charts, scatter plots, etc.)

## 📋 Requirements

- Python 3.7+
- pandas
- matplotlib
- seaborn
- numpy
- xlsxwriter

## 🤝 Contributing

This project is designed to be modular and extensible. Key areas for enhancement:

1. **Data Sources**: Integrate with real healthcare databases
2. **Advanced Analytics**: Add predictive modeling and trend analysis
3. **Interactive Dashboards**: Create web-based visualization tools
4. **Enhanced Excel Features**: Add pivot tables, conditional formatting, and advanced charts
5. **Real-time Monitoring**: Implement live data streaming analysis
6. **Additional Chart Types**: Pie charts, scatter plots, heatmaps, and more

## 📄 License

This project is open source and available under the MIT License.
