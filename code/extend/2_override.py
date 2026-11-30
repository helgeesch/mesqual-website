node_spec = ModelFlagSpec(
    name='Node.Model', description='Nodes with a region.',
    index='Node', topology_type=TopologyTypeEnum.Node,
    memberships={'country': 'Country.Model',
                 'region': 'Region.Model'})
@StudyDataset.register_interpreter(
    override_interpreter=DummyModelInterpreter, version=1)
class NodeModelWithRegion(DummyModelInterpreter):
    flag_specs = tuple(node_spec if s.name == 'Node.Model'
        else s for s in DummyModelInterpreter.flag_specs)
    def _fetch(self, flag, effective_config, **params):
        df = super()._fetch(flag, effective_config, **params)
        if flag == 'Node.Model':
            df['region'] = df['country'].map(REGION_OF_COUNTRY)
        return df
