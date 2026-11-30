import plotly.express as px
from mesqual.utils.pandas_utils import flatten_df

# Same data as the heatmap, different visualization
flag = 'Country.Results.price'
data = flatten_df(study.scen.fetch(flag))

# Interactive line chart
fig = px.line(
    data,
    x='time', y='value',
    color='Country', line_dash='dataset',
    title='Country prices [EUR/MWh]',
)
