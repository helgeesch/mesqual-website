StudyDataset.register_area_layer(AreaLayer(
    name='Region', index='Region',
    base_model='Node.Model', layer_model='Region.Model',
    description='Nodes grouped by region.',
))

# Every area flag of the platform now exists per region too:
# Region.Results.price, Region.Results.demand_total, ...
