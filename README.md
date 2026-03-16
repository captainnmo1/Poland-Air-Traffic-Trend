# Analysing Air Traffic Trends in Poland

## Author Details
Name: [Mohib]  
Surname: [Usman]


## Project Description
This project analyzes air traffic data from Polish airports by the number of flights.
The goal of the project is to explore air traffic trends over time, compare airports, and understand the impact of the COVID-19 pandemic on air travel.

The analysis includes data loading, basic cleaning, visualization, and SQL-based queries performed within the Jupyter Notebook.

## Objectives 

-The key goals of this project are to:
-Explore air traffic trends across Polish airports
-Compare total flight volumes between airports
-Identify changes in air traffic over time
-Examine the impact of the COVID-19 pandemic on flight activity
-Present insights through both static analysis and an interactive dashboard

## Dataset
The datasets used in this project contains information about air traffic in Poland, including airport names, flight dates, the number of departure and arrival flights.
The dataset for the Poland traffic was extracted after compiling the data under the section Airport Traffic (from 2016) from the link provided below. All the datasets were compiled and the data for Poland from 2016-2025 was extracted into the CSV file which is attatched in the zip file. the python code for extracting the data for poland from the combined dataset can be found in the datasets folder of the zip file.
(Important!!): The data has been already prepared and saved as Poland air traffic.csv for easier access for the reader , for reference data can be verified by the datasets  by downloading the datasets from the given link and combined. 
Download the datasets for years 2016-2025 into a single folder and run the code given in the file named as (dataset compilation and extraction.ipynb) to combine and compile 

Datasets download link:  
https://ansperformance.eu/csv/ 

---

## How to Run the Project
1. ( Important!! ) Download the Poland air traffic.csv Dataset which has been prepared for this project to run.
2. Open the Jupyter Notebook file (`python project.ipynb`)
3. Make sure Python is installed
4. Install required libraries if needed:
   - pandas
   - numpy
   - matplotlib
      - sqlite3
  - seaborn
5. Run the notebook cells in order from top to bottom
6. To Run streamlit open Terminal in file and run using this 
code: streamlit run app.py 


## Special Instructions
- No additional configuration is required
- SQL queries are executed within the notebook

