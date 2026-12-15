import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

RFM = ['Days_Since_Order', 'Orders', 'Total_INR']
COST = ['Spend', 'Revenue', 'Conversions']
BENCH = ['Monthly_Price', 'Engagement_Rate', 'Customer_Rating']
SCHEMA = {
    'Campaigns': (['Date', 'Channel'], COST),
    'Customers': (['Customer_ID'], RFM),
    'Reviews': (['Review'], []),
    'Competitors': (['Company', 'Positioning'], BENCH)
}


def demo():
    rng = np.random.default_rng(17)
    rows = []
    for i, day in enumerate(pd.date_range('2026-11-01', periods=28)):
        for name, ratio in [('Search', 3), ('Social', 2), ('Email', 5)]:
            spend = int(rng.integers(500, 1800))
            sales = round(spend * ratio * rng.uniform(.8, 1.2) * (1.15 if i >= 21 else 1))
            rows.append([day, name, spend, sales, sales // 450])
    customers = []
    for d, orders, value in [(6, 19, 15000), (12, 12, 5300), (35, 2, 850), (118, 8, 6500)]:
        for _ in range(30):
            customers.append([f'C{len(customers)+1:03}', d + rng.integers(9),
                              orders + rng.integers(3), value + rng.integers(600)])
    rivals = [['North', 'Quick setup', 999, 3.5, 4.2],
              ['Lake', 'Agency teams', 1499, 4.8, 4.5],
              ['Cedar', 'Solo creators', 799, 5.2, 4.3]]
    reviews = [['Great support and excellent value!'], ['The invoice arrived today.'],
               ['The mobile app is painfully slow and terrible.'], ['Love the new reports!']]
    return {k: pd.DataFrame(v, columns=a+b) for (k, (a,b)), v in
            zip(SCHEMA.items(), [rows, customers, reviews, rivals])}


def validate(key, data):
    labels, numeric = SCHEMA[key]
    if data.empty or not set(labels+numeric) <= set(data):
        raise ValueError('Expected rows with ' + ', '.join(labels+numeric))
    df = data[labels+numeric].copy()
    for col in labels:
        df[col] = df[col].fillna('').astype(str).str.strip()
        if df[col].eq('').any():
            raise ValueError(f'Missing {col}')
    for col in numeric:
        df[col] = pd.to_numeric(df[col], errors='coerce')
        if not np.isfinite(df[col]).all() or df[col].lt(0).any():
            raise ValueError(f'Check {col} for missing, negative or non-numeric values')
    if key == 'Campaigns':
        df['Date'] = pd.to_datetime(df.Date, format='%Y-%m-%d', errors='coerce')
        if df.Date.isna().any():
            raise ValueError('Use YYYY-MM-DD dates')
    if key == 'Customers':
        if df.Customer_ID.duplicated().any() or len(df[RFM].drop_duplicates()) < 4:
            raise ValueError('Use unique IDs and at least four distinct purchasing profiles')
    if key == 'Competitors':
        if len(df)<2 or df.Company.duplicated().any() or df.Customer_Rating.gt(5).any():
            raise ValueError('Use two or more unique companies with ratings from 0 to 5')
    return df


def segment(df):
    x = StandardScaler().fit_transform(df[RFM])
    groups = KMeans(n_clusters=4, random_state=42, n_init=10).fit_predict(x)
    out = df.assign(Group=groups+1)
    summary = out.groupby('Group')[RFM].mean().round(1)
    summary.insert(0, 'Customers', out.groupby('Group').size())
    def suggestion(row):
        if row.Days_Since_Order > df.Days_Since_Order.quantile(.75):
            return 'Test reactivation'
        if row.Total_INR >= df.Total_INR.quantile(.75):
            return 'Test VIP perks'
        if row.Orders >= df.Orders.median():
            return 'Test referrals'
        return 'Test a reorder reminder'
    summary['Experiment'] = summary.apply(suggestion, axis=1)
    return out, summary


def weekly(df):
    daily = df.groupby('Date')[COST].sum().sort_index()
    days = pd.date_range(end=daily.index.max(), periods=14)
    if not days.isin(daily.index).all():
        return daily, None
    recent = daily.loc[days]
    return daily, pd.DataFrame({'Prior 7 days': recent.iloc[:7].sum(),
                                'Latest 7 days': recent.iloc[7:].sum()})


def plan(df, budget):
    table = df.groupby('Channel')[COST].sum()
    table['ROAS'] = table.Revenue.div(table.Spend.where(table.Spend > 0))
    total = table.Spend.sum()
    if total > 0:
        baseline = table.Spend / total
        weights = table.ROAS.fillna(0)
        trial = .9 * baseline + .1 * weights / weights.sum() if weights.sum() else baseline
        table['Baseline INR'] = baseline * budget
        table['Trial INR'] = trial * budget
    return table


def sentiment(df):
    model = SentimentIntensityAnalyzer()
    scores = df.Review.map(lambda s: model.polarity_scores(s)['compound'])
    return df.assign(Score=scores, Sentiment=np.select(
        [scores >= .05, scores <= -.05], ['Positive', 'Negative'], default='Neutral'))
