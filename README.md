<div align="center">

# GrowthLens AI

**Marketing analytics for the next campaign decision**

[Explore the app code](https://github.com/K2ushal/GrowthLens-AI/tree/growthlens-studio/studio) · [Try the demo](#run-locally) · [Review the tests](https://github.com/K2ushal/GrowthLens-AI/blob/growthlens-studio/studio/test_studio.py)

![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-22577A?style=flat-square&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/UI-Streamlit-BA343A?style=flat-square&logo=streamlit&logoColor=white)
![scikit-learn](https://img.shields.io/badge/Segmentation-K--Means-087E76?style=flat-square)
![MIT](https://img.shields.io/badge/License-MIT-334155?style=flat-square)

</div>

**You have ₹1,00,000 to spend next month. Which channel deserves a bigger test?** GrowthLens compares historical returns, models a small budget shift and helps you choose an audience and a success metric. Export a PDF brief for the next planning meeting.

![GrowthLens Performance dashboard showing three channels, campaign KPIs and daily revenue versus spend](docs/performance.jpg)

## A budget decision in 60 seconds

The built-in **synthetic demo** covers 28 days, three channels and 120 customer profiles. You can reproduce the figures below without an account, API key or CSV upload.

Open **Performance**, keep all three channels selected and set the trial budget to ₹1,00,000.

| Channel | Historical ROAS | Current mix | Trial mix |
|:--|--:|--:|--:|
| Email | 5.07× | ₹31,905 | ₹33,661 |
| Search | 3.05× | ₹34,409 | ₹33,948 |
| Social | 2.13× | ₹33,685 | ₹32,391 |

*Amounts are rounded independently. Both scenarios use the same total budget before rounding.*

**Suggested experiment.** Test a modest increase in email spend. Email generated the highest revenue per rupee in the sample, but extra sends could reach a less responsive audience. Compare revenue per eligible customer against a randomized holdout and monitor unsubscribes before scaling.

The [allocation logic](https://github.com/K2ushal/GrowthLens-AI/blob/growthlens-studio/studio/engine.py) keeps 90% of the existing spend mix and distributes 10% in proportion to historical return on ad spend (ROAS). It excludes channels with zero spend. The scenario is a hypothesis for an experiment. It does not estimate incremental lift.

## From audience data to an experiment

![Customers screen showing four K-Means groups by order recency and total spend](docs/customers.jpg)

One demo group averages **122 days since its last order** despite averaging nearly **nine orders**. A useful next test is a reactivation message with a holdout group. Measure repeat purchases over the same window for both groups.

| Workspace | What you can investigate | How it works |
|:--|:--|:--|
| **Performance** | Did revenue rise faster than spend? | Compares consecutive seven-day windows and flags gaps in daily coverage. |
| **Customers** | Who might respond to a reminder? | Standardizes purchase recency, frequency and spend, then fits four K-Means clusters. |
| **Reviews** | Which complaints need a closer read? | Scores English feedback with VADER and lets you inspect individual reviews. |
| **Competitors** | How does our offer compare? | Compares price, engagement and ratings against peers in an uploaded CSV. |
| **Strategy** | What should we test next? | Pairs a goal with a metric and optionally drafts copy using a local Ollama model. |

The four data sources are independent. Campaign filters do not link individual customers to channels. The app labels demo and uploaded data separately in the workspace and PDF.

## Run locally

The runnable app lives on the [`growthlens-studio` branch](https://github.com/K2ushal/GrowthLens-AI/tree/growthlens-studio/studio). Use Python 3.11 or 3.12 and Git. These commands create a separate checkout.

```bash
git clone --branch growthlens-studio --single-branch https://github.com/K2ushal/GrowthLens-AI.git GrowthLens-demo
cd GrowthLens-demo
```

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r studio\requirements.txt
.\.venv\Scripts\python.exe -m streamlit run studio\app.py
```

<details>
<summary><strong>macOS and Linux</strong></summary>

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r studio/requirements.txt
.venv/bin/python -m streamlit run studio/app.py
```

</details>

Open [localhost:8501](http://localhost:8501). To try your own data, expand **Import data → CSV**, download a template and upload a matching file. Use pseudonymous customer IDs.

### Verify the implementation

From the repository root with the virtual environment active, run `python -m unittest discover -s studio`. The suite checks the budget total, zero spend, missing dates, invalid inputs, segmentation counts, all five Streamlit views and PDF generation.

[Setup and optional Ollama instructions](https://github.com/K2ushal/GrowthLens-AI/blob/growthlens-studio/studio/README.md) · [Analytics engine](https://github.com/K2ushal/GrowthLens-AI/blob/growthlens-studio/studio/engine.py) · [Streamlit interface](https://github.com/K2ushal/GrowthLens-AI/blob/growthlens-studio/studio/app.py)

---

Developed by [Kushal Khadse](https://github.com/K2ushal) · [MIT License](LICENSE) · Inspired by [InsightFlow AI](https://github.com/amruthasathish7/InsightFlow-AI)
