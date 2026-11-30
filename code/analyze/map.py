import folium
from mesqual.kpis import Aggregations, FlagAggKPIBuilder
from mesqual.visualizations import folviz, valmap
# Mean price per country, one layer per scenario
kpi_defs = (FlagAggKPIBuilder().for_flag('Country.Results.price')
            .with_aggregation(Aggregations.Mean).build())
study.scen.add_kpis_from_definitions_to_all_child_datasets(kpi_defs)
colors = valmap.SegmentedContinuousColorscale({(30, 70): 'YlOrRd'})
areas = folviz.AreaGenerator(folviz.AreaFeatureResolver(
    fill_color=folviz.PropertyMapper.from_kpi_value(colors)))
m = folium.Map(tiles=None, location=[48, 11], zoom_start=6)
folviz.KPICollectionMapVisualizer(areas).generate_and_add_feature_groups_to_map(
    study.scen.get_merged_kpi_collection(), m, show='first')
folviz.legends.ContinuousColorscaleLegend(colors, title='EUR/MWh').add_to(m)
folium.LayerControl().add_to(m)
