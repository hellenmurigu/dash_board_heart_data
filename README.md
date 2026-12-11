# Framingham Heart Study Data Explorer

An interactive Streamlit dashboard for exploring the supplied `fhs.csv` dataset.

## Features
- Dataset overview and summary metrics
- Filters for baseline sex, age, smoking and diabetes
- Histograms, boxplots and descriptive statistics
- Comparisons of baseline measurements by groups
- Cardiovascular outcome counts and age comparisons
- Follow-up time distributions
- Missing-data assessment
- View and download filtered records

## Run locally

1. Install Python 3.10 or newer.
2. Open a terminal in this project folder.
3. Install the packages:

   ```bash
   pip install -r requirements.txt
   ```

4. Start the app:

   ```bash
   streamlit run app.py
   ```

The app will open in your browser. If `fhs.csv` is in the same folder as `app.py`, it loads automatically. Otherwise, upload the CSV using the sidebar.

## Deploy using GitHub and Streamlit Community Cloud

1. Create a new GitHub repository.
2. Upload `app.py`, `requirements.txt`, `README.md`, and `fhs.csv` (if you want the data stored in the repository).
3. Sign in to Streamlit Community Cloud using your GitHub account.
4. Choose **Create app**, select your repository and branch, and set the main file path to `app.py`.
5. Deploy.

If you do not want to publish the dataset in a public GitHub repository, do not upload `fhs.csv`. Deploy the app without it and upload the data through the app's sidebar when using the dashboard. Check that you have permission to share the dataset before making it public.

## Dataset notes

The supplied CSV has 4,434 records and 75 columns. It includes:
- Participant identifier (`randid`)
- Outcomes such as `death`, `angina`, `hospmi`, `anychd`, `stroke`, `cvd` and `hyperten`
- Baseline measurements with suffix `1`
- Follow-up examination measurements with suffixes `2` and `3`
- Follow-up time variables such as `timedth`, `timecvd` and `timechd`

Some columns contain substantial missingness. The dashboard reports missingness rather than automatically imputing values.

## Important limitation

This is an educational descriptive-analysis dashboard. It is not a clinical decision-support tool, does not diagnose conditions, and does not estimate an individual's medical risk.
