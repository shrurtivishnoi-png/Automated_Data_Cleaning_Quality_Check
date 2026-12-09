
from pathlib import Path

project_dir = Path("/content/DataClean-Pro-GitHub")
project_dir.mkdir(exist_ok=True)

readme = r"""# DataClean Pro
### Automated Data Cleaning, Data Quality Analysis & AI-Powered Insights

**DataClean Pro** is a Python-based web application built with Streamlit that helps users identify common data-quality issues, clean messy datasets, explore data quality, and obtain AI-assisted recommendations.

The project demonstrates how data preparation tasks can be made more structured and accessible through automation and AI integration.

---

## 1. Business Problem

Businesses often work with data collected from multiple sources, such as Excel files, CSV exports, customer records, and operational reports.

This data may contain:

- Missing or incomplete values.
- Duplicate records.
- Extra spaces and inconsistent text formatting.
- Different date formats and invalid dates.
- Incorrect or inconsistent data types.
- Inconsistent category or status values.
- Potential outliers and unusual numerical values.

These issues can affect reporting accuracy, dashboards, business analysis, and decision-making.

**DataClean Pro addresses this problem** by providing a single interface to inspect data quality, identify common issues, apply cleaning operations, and download cleaned data.

## 2. Business Use Cases

The application can support data preparation workflows in areas such as:

| Business Area | Potential Use |
|---|---|
| Sales & Marketing | Clean customer and sales records before reporting. |
| HR & Recruitment | Identify missing or duplicate employee records. |
| Finance & Operations | Improve consistency in transaction and operational data. |
| Customer Analytics | Prepare customer datasets for segmentation and analysis. |
| Business Intelligence | Prepare more reliable data for dashboards and reports. |

These are potential use cases; the project is a portfolio application, not a production deployment for these businesses.

## 3. Key Features

### Data Upload & Preview
- Upload CSV and Excel datasets.
- Preview uploaded data.
- Inspect dataset structure and column information.

### Automated Data Quality Checks
- Identify missing values.
- Detect duplicate records.
- Identify extra spaces.
- Find inconsistent capitalization.
- Inspect data types and date-related issues.
- Identify empty rows and columns.
- Detect potential numerical outliers using IQR and Z-score methods.

### Data Cleaning
- Handle missing values.
- Remove duplicate records.
- Standardize text formatting.
- Address data type and date-format inconsistencies.
- Remove unnecessary spaces and empty rows or columns.

### Data Profiling & Visualization
- Explore dataset dimensions and column information.
- Review data quality issues.
- View charts and data summaries.
- Use an Issue Explorer to inspect detected problems.

### Downloadable Outputs
- Download cleaned datasets.
- Export data quality reports.
- Work with cleaned data in CSV and Excel formats.

### Gemini AI Dataset Assistant
The application includes a Gemini-powered assistant that can:
- Review dataset-level metadata.
- Summarize missing values and duplicate counts.
- Explain potential data-quality issues.
- Suggest possible data-cleaning improvements.
- Answer questions about the dataset structure.

**Privacy-conscious design:** The assistant's implemented analysis uses dataset metadata rather than sending raw dataset records to Gemini.

---

## 4. How the Application Works

1. Upload a CSV or Excel file.
2. Preview the original dataset.
3. Run data-quality checks.
4. Explore detected issues.
5. Apply available cleaning operations.
6. Review cleaned data and visual summaries.
7. Ask the Gemini AI Assistant for dataset-level insights.
8. Download the cleaned dataset and quality report.

---

## 5. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language and application logic |
| Streamlit | Interactive web application interface |
| Pandas | Data manipulation and cleaning |
| NumPy | Numerical operations |
| OpenPyXL | Excel file handling |
| Google Gemini API | AI-powered dataset insights |
| Google Colab | Development and testing environment |
| Git & GitHub | Version control and project hosting |

### AI Tools Used

- **Google Gemini API:** Integrated into the application as the Gemini AI Dataset Assistant.
- **ChatGPT:** Used as a development assistant for coding guidance, debugging, and improving project documentation.

The Gemini integration uses the `gemini-3.5-flash-lite` model.

---

## 6. Development Challenges & Solutions

| Challenge | Approach / Solution |
|---|---|
| Handling inconsistent datasets | Used Pandas-based data inspection and cleaning operations. |
| Detecting different types of data-quality issues | Developed checks for missing values, duplicates, formatting, dates, and outliers. |
| Visualizing histogram intervals | Converted interval labels into strings and structured the chart data for Streamlit. |
| Gemini model availability | Tested API model access and selected a compatible model. |
| Protecting API credentials | Used Streamlit secrets to keep the Gemini API key outside the application source code. |
| Running the application in Colab | Configured Streamlit to run on a network-accessible port using the Colab proxy. |

---

## 7. Testing & Results

The application was tested using a deliberately messy sample dataset containing:

- 32 rows and 11 columns.
- Duplicate records.
- Missing values.
- Extra spaces and inconsistent capitalization.
- Mixed and invalid date values.
- An invalid email entry.
- An inconsistent status value.
- An unusually high numerical value.

### Testing Objectives

- Verify CSV and Excel upload functionality.
- Check whether data-quality issues can be identified.
- Test cleaning operations and downloadable outputs.
- Verify chart rendering.
- Test the Gemini AI Dataset Assistant.

### Project Outcome

The project brings multiple data-quality inspection and cleaning tasks into one Streamlit interface. It demonstrates a practical workflow for preparing messy data before further analysis and reporting.

**Note:** Exact before-and-after cleaning metrics should be added after recording the results from a completed test run. The sample dataset dimensions above describe the test input, not the number of successfully corrected records.

---

## 8. Skills Demonstrated

- Data Cleaning and Data Preprocessing
- Exploratory Data Analysis (EDA)
- Data Quality Checks
- Missing Value and Duplicate Handling
- Data Profiling
- Outlier Detection
- Python Programming
- Pandas and NumPy
- Data Visualization
- Streamlit Application Development
- API Integration
- AI-Assisted Data Analysis
- Debugging and Problem Solving
- GitHub Project Documentation

---

## 9. Installation & Setup

### Step 1: Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/DataClean-Pro.git
cd DataClean-Pro
```

### Step 2: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Configure Gemini API Key

Create a file named `.streamlit/secrets.toml` and add:

```toml
GEMINI_API_KEY = "YOUR_GEMINI_API_KEY"
```

Never upload this file or your actual API key to GitHub.

### Step 4: Run the application

```bash
streamlit run app.py
```

---

## 10. Project Structure

```text
DataClean-Pro/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
└── .streamlit/
    └── secrets.toml  # Local configuration only; not committed
```

---

## 11. Future Improvements

- Add more configurable cleaning strategies.
- Support larger datasets with improved performance.
- Add downloadable before-and-after quality comparisons.
- Expand AI-assisted recommendations.
- Add more data validation rules.
- Improve data-quality metrics and reporting.

---

## 12. Project Information

**Project Name:** DataClean Pro  
**Project Type:** Data Analytics / Data Cleaning / AI Integration  
**Application:** Streamlit Web App  
**Development Status:** Portfolio Project

---

*Built to demonstrate practical data-cleaning, data-quality analysis, Python development, and AI integration skills.*
"""

readme_path = project_dir / "README.md"
readme_path.write_text(readme, encoding="utf-8")

print("Professional README.md created successfully!")
print("Saved at:", readme_path)
print("\nProject files:")
for file in sorted(project_dir.iterdir()):
    print("-", file.name)

