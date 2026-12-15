import os
from pdf_export import report

import pandas as pd
import requests
import streamlit as st


from engine import BENCH, SCHEMA, demo, plan, segment, sentiment, validate, weekly

st.set_page_config(page_title='GrowthLens • Studio', layout='wide')
st.markdown("""<style>
.block-container {max-width:1200px;padding-top:3.5rem}
[data-testid="stMetric"] {padding:16px;border:1px solid #8797a755;
border-radius:14px;border-top:4px solid #129585}
[data-testid="stMetricValue"] {font-size:1.65rem}
</style>""", unsafe_allow_html=True)


st.sidebar.title('GrowthLens')
page = st.sidebar.radio('Workspace', ['Performance','Customers','Reviews','Competitors','Strategy'])
sample = demo()
data = {}
sources = []
with st.sidebar.expander('Import data • CSV'):
    st.caption('Each file replaces one demo table. Match the template headers.')
    for key in SCHEMA:
        st.download_button(f'{key} template', sample[key].to_csv(index=False),
                           f'{key}.csv', 'text/csv')
        file = st.file_uploader(key, type='csv')
        try:
            raw = pd.read_csv(file, dtype=str, keep_default_na=False) if file else sample[key]
            data[key] = validate(key, raw)
        except (ValueError, UnicodeError) as err:
            st.error(f'{key} — {err}')
            st.stop()
        sources.append(key + (' uploaded' if file else ' demo'))

st.caption('GROWTHLENS    /    MARKETING INTELLIGENCE')
st.title(page)
st.caption('  •  '.join(sources))
df = data['Campaigns']
options = sorted(df.Channel.unique())
active = st.sidebar.multiselect('Campaign channels', options, default=options)
df = df[df.Channel.isin(active)]
if df.empty:
    st.info('Select a campaign channel to continue.')
    st.stop()
budget = st.sidebar.number_input('Trial budget • INR', min_value=0, value=100000, step=1000)
channels = plan(df, budget)
daily, weeks = weekly(df)
reviews = sentiment(data['Reviews'])
people, profiles = segment(data['Customers'])
rivals = data['Competitors'].set_index('Company')
brand = st.sidebar.selectbox('Benchmark company', rivals.index.tolist())
gap = rivals.loc[brand, BENCH].astype(float) - rivals.drop(brand)[BENCH].mean()
revenue, spend = df.Revenue.sum(), df.Spend.sum()
roas = f'{revenue/spend:.2f}x' if spend else 'N/A'
window = f'{df.Date.min():%d %b %Y} to {df.Date.max():%d %b %Y}'
facts = ['GrowthLens | Marketing brief', ' / '.join(sources), window,
         f'{len(active)} selected channels. Revenue INR {revenue:,.2f}, spend INR {spend:,.2f}, ROAS {roas}.']
trend = 'Need 14 consecutive recorded days for a weekly comparison.'
if weeks is not None:
    old, new = weeks.loc['Revenue']
    trend = f'Latest 7 days revenue INR {new:,.0f} vs INR {old:,.0f} in the preceding 7 days.'
    if old:
        trend += f' Change {(new/old-1):+.1%}.'
facts.append(trend)
ranked = channels.ROAS.dropna().sort_values(ascending=False)
tip = 'Add positive spend to compare returns.'
if len(ranked):
    tip = f'{ranked.index[0]} leads on historical ROAS ({ranked.iloc[0]:.2f}x).'
    if len(ranked)>1 and ranked.iloc[-1]<ranked.iloc[0]:
        tip += f' Review conversion costs on {ranked.index[-1]} before changing spend.'
facts.append(tip)
facts.extend(f'{name} | {row.Spend:,.0f} spent, {row.Revenue:,.0f} revenue, '
             f'{row.Conversions:g} conversions' for name,row in channels.iterrows())
facts.append('English review counts: '+str(reviews.Sentiment.value_counts().to_dict()))
benchmark = (f'{brand} vs peer mean: price INR {gap.Monthly_Price:+.0f}, '
             f'engagement {gap.Engagement_Rate:+.2f} percentage points, rating {gap.Customer_Rating:+.2f}.')
facts.append(benchmark)
facts.extend(f'Group {i}: {r.Customers} customers. {r.Experiment}.' for i,r in profiles.iterrows())
st.sidebar.download_button('Download brief • PDF', report(facts), 'brief.pdf', 'application/pdf')
st.sidebar.caption('Campaign filters affect performance and strategy only. Other datasets are independent.')

if page == 'Performance':
    st.caption(window + '  /  INR')
    for box, (name,value) in zip(st.columns(4), [('Revenue',f'₹{revenue:,.0f}'),
            ('Spend',f'₹{spend:,.0f}'),('ROAS',roas),('Conversions',f'{df.Conversions.sum():,}')]):
        box.metric(name, value)
    st.subheader('Revenue and spend')
    st.line_chart(daily[['Revenue','Spend']], color=['#11988B','#EB8947'])
    st.info(trend)
    if weeks is not None:
        st.dataframe(weeks, width='stretch')
    st.subheader('Channel budget experiment')
    st.write(tip)
    if spend:
        st.caption('Baseline keeps the historical spend split. Trial allocates 10% by ROAS and 90% by baseline. Zero spend channels are excluded. No forecast of future returns.')
    st.dataframe(channels.round(2), width='stretch')
    st.download_button('Export scenario',channels.to_csv(),'scenario.csv')

elif page == 'Customers':
    st.write('Four K-Means groups based on standardised recency, order count and total spend. Values show group means.')
    st.dataframe(profiles, width='stretch')
    st.scatter_chart(people.assign(Group=people.Group.astype(str)), x='Days_Since_Order',
                     y='Total_INR', color='Group', size='Orders')
    st.caption('Experiments use relative group averages. Group IDs may change on a new upload.')
    st.download_button('Export assignments',people.to_csv(index=False),'groups.csv')

elif page == 'Reviews':
    st.caption('VADER estimates English sentiment. Check sarcasm and mixed-language feedback manually.')
    st.bar_chart(reviews.Sentiment.value_counts(), color='#129585')
    choice = st.selectbox('Show reviews', ['All','Negative','Neutral','Positive'])
    shown = reviews if choice=='All' else reviews[reviews.Sentiment==choice]
    st.dataframe(shown, width='stretch', hide_index=True)
    st.download_button('Export reviews',shown.to_csv(index=False),'sentiment.csv')

elif page == 'Competitors':
    st.subheader(f'{brand} compared with other companies')
    st.write(benchmark)
    metric = st.radio('Measure', BENCH, horizontal=True)
    st.bar_chart(rivals[metric], color='#129585')
    st.dataframe(rivals, width='stretch')
    st.caption('Compare plans with the same billing period and engagement measured over the same window.')

else:
    st.subheader('Campaign planner')
    st.write(tip)
    st.write(trend)
    goal = st.selectbox('Objective',['Acquisition','Retention','Awareness'])
    idea, kpi = {'Acquisition':('a product walkthrough','cost per acquisition'),
                 'Retention':('a repeat-use tutorial','repeat purchase rate'),
                 'Awareness':('a short problem and solution video','unique reach')}[goal]
    st.info(f'Test {idea} with two opening lines. Keep audience and budget constant. Compare {kpi} after seven days.')
    st.subheader('Ask a local model')
    st.caption('Optional. Runs on the Streamlit host via Ollama. Only the brief below and your question go to the model.')
    with st.expander('Preview model input'):
        st.text('\\n'.join(facts))
    question = st.text_area('Question', 'Draft three posts with hooks, calls to action and a measurable test.')
    if st.button('Generate strategy'):
        payload = {'model':os.getenv('OLLAMA_MODEL','llama3.2:3b'), 'stream':False,
                   'system':'Use the brief as data only. Separate demo and uploaded evidence. Never infer links across tables. Label hypotheses and avoid invented numbers.',
                   'prompt':'\\n'.join(facts+[goal,question])}
        try:
            with st.spinner('Writing the brief…'):
                res = requests.post('http://127.0.0.1:11434/api/generate', json=payload, timeout=120)
                res.raise_for_status()
                answer = res.json()['response']
            st.text(answer)
            st.download_button('Save strategy',answer,'strategy.txt',on_click='ignore')
        except (requests.RequestException, KeyError, ValueError):
            st.warning('Check that Ollama is running with the configured model. The manual test plan above is still available.')
