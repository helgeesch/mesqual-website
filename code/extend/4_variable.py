@StudyDataset.register_interpreter
class NodeNetPositionInterpreter(DummyInterpreter):
    flag_specs = (TimeSeriesFlagSpec(
        name='Node.Results.net_position', unit=Units.MW,
        description='Generation minus demand.',
        model_flag='Node.Model', fill_value=0),)
    INPUT_FLAGS = {'Node.Results.net_position': (
        'Generator.Results.generation', 'Generator.Model',
        'Node.Results.demand_total')}
    def _fetch(self, flag, effective_config, **params):
        fetch = self.parent_dataset.fetch
        gen = fetch('Generator.Results.generation', effective_config)
        node = fetch('Generator.Model', effective_config)['node']
        demand = fetch('Node.Results.demand_total', effective_config)
        return gen.T.groupby(node).sum().T.sub(demand, fill_value=0)
