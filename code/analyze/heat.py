from mesqual.visualizations import TimeSeriesDashboardGenerator

# Fetch country prices of all scenarios and comparisons
flag = 'Country.Results.price'
data = study.scen_comp.fetch(flag).droplevel('type', axis=1)

# Create an interactive heatmap dashboard
gen = TimeSeriesDashboardGenerator(
    x_axis='date',
    facet_col='dataset',
    facet_row='Country',
    per_facet_col_colorscale=True,
)
fig = gen.get_figure(data, title='Country prices [EUR/MWh]')
