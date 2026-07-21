# Marketing Campaign Performance Dashboard

A marketing analytics dashboard built with **Dash** and **Plotly** for analyzing campaign performance across companies, marketing channels, customer segments, and locations. The dashboard provides interactive visualizations, real-time filtering, KPI tracking, and a dedicated section for 3D data exploration.

**Live Demo:** https://market-analysis-dze3.onrender.com

---

## Overview

This project helps explore marketing campaign data through interactive dashboards. Users can filter data by company, campaign type, marketing channel, and location, with all charts and KPIs updating instantly based on the selected filters.

The dashboard also includes downloadable filtered data and a separate page containing interactive 3D visualizations for multivariate analysis.

---

## Features

* Interactive KPI cards displaying:

  * Total campaigns
  * Total clicks
  * Total impressions
  * Average ROI
  * Average conversion rate
  * Average engagement score

* Interactive charts including:

  * ROI by campaign type
  * Campaign distribution by marketing channel
  * Clicks by location
  * ROI distribution
  * Engagement score by customer segment
  * Acquisition cost analysis
  * Monthly ROI trend

* Global filters for:

  * Company
  * Campaign Type
  * Marketing Channel
  * Location

* Reset button to clear all applied filters

* Download filtered data as a CSV file

* Dedicated 3D analytics page featuring:

  * Marketing Intelligence
  * Performance Flow
  * Bubble Intelligence

* Responsive dark-themed interface with a collapsible sidebar

---

## Technologies Used

* Python
* Dash
* Plotly
* Pandas
* HTML & CSS
* Gunicorn
* Render

---

## Project Structure

```text
market-analysis/
│
├── app.py
├── requirements.txt
├── 45_cleaned.csv
├── assets/
│   └── style.css
└── README.md
```

---

## Installation

Clone the repository:

```bash
git clone https://github.com/bhoyarsneha9/market-analysis.git
cd market-analysis
```

Create a virtual environment (recommended):

```bash
python -m venv venv
```

Activate the environment:

Windows

```bash
venv\Scripts\activate
```

macOS/Linux

```bash
source venv/bin/activate
```

Install the required packages:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python app.py
```

Open the application in your browser:

```
http://127.0.0.1:8050
```

---

## Dataset

The dashboard uses the `45_cleaned.csv` dataset, which contains marketing campaign information such as:

* Campaign ID
* Company
* Campaign Type
* Marketing Channel
* Target Audience
* Customer Segment
* Clicks
* Impressions
* Conversion Rate
* ROI
* Engagement Score
* Acquisition Cost
* Date
* Location

---

## Deployment

The application is deployed on Render using Gunicorn.

Build command:

```bash
pip install -r requirements.txt
```

Start command:

```bash
gunicorn app:server
```

If you want to deploy your own version:

1. Fork or clone the repository.
2. Push it to your GitHub account.
3. Create a new Web Service on Render.
4. Connect the repository.
5. Use the build and start commands above.
6. Deploy the application.

**Note:** If you're using Render's free plan, the service may go to sleep after a period of inactivity. The first request after that can take a short time to load.

---

## License

This project is licensed under the MIT License.

---

## Author

**Sneha Bhoyar**

GitHub: https://github.com/bhoyarsneha9
