# GrowthLens Studio

A standalone Streamlit workspace for campaign planning. This directory is independent of any existing root app. All built-in examples are synthetic. No live scraping or advertising account connections are required.

## Windows PowerShell

From the repository root with Python 3.11 or 3.12 available, run

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r studio\requirements.txt
.\.venv\Scripts\python.exe -m streamlit run studio\app.py
```

Keep the environment outside commits. For tests, run the following from the repository root.

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s studio
```

## Demo walkthrough

1. In Performance, compare the last two recorded seven-day windows. The demo shows INR 97,192 in the latest week. Deselect a channel to recompute totals.
2. Change the trial budget. The experiment preserves 90% of the historical allocation and distributes 10% in proportion to channel ROAS. This is a heuristic without causal inference, saturation or margin modelling.
3. Inspect Customers. The model standardises days since last order, orders and total INR before clustering. Use a common cut-off date and purchase window. Four groups are fixed for exploration. Suggestions are rules, not predictions of churn.
4. Review English sentiment labels and competitor differences. Treat synthetic data as a demonstration only.
5. Download the PDF. For uploads, expand Import data and use the template headers. All tables are independent, so changing one does not update the others. Include zero-activity rows when appropriate. A day is considered present if any selected channel has a row. Use only trusted CSV inputs and pseudonymous IDs. The PDF uses Latin-1 and replaces unsupported characters.

## Optional local generation

Install Ollama on the machine running Streamlit, start it and run `ollama pull llama3.2:3b`. To use another installed model, set `$env:OLLAMA_MODEL = "model-name"` before launching. Strategy sends the displayed summary, goal and question to the local Ollama API only when Generate strategy is clicked. Check generated claims against the data. The rule-based experiment is available without a model. Run locally for private datasets.

## Scope

Original implementation using Python, Streamlit, scikit-learn, VADER and ReportLab. Campaign dashboard concept inspired by [InsightFlow AI](https://github.com/amruthasathish7/InsightFlow-AI). No third-party repository files are included. The repository licence covers this implementation.
