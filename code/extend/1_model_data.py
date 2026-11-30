@StudyDataset.register_interpreter
class RegionModelInterpreter(DummyInterpreter):
    flag_specs = (ModelFlagSpec(
        name='Region.Model', index='Region',
        description='Groups of countries.',
        topology_type=TopologyTypeEnum.Area),)
    INPUT_FLAGS = {'Region.Model': ('Country.Model',)}
    def _fetch(self, flag, effective_config, **params):
        countries = self.parent_dataset.fetch(
            'Country.Model', effective_config)
        region = countries.index.map(REGION_OF_COUNTRY)
        grouped = countries[['geometry']].groupby(
            region.rename('Region'))
        return grouped.agg(shapely.union_all)
