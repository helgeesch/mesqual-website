from mesqual import StudyManager
from mesqual.testing import DummyScenario

base = DummyScenario(name='base', start='2024-03-28', days=3,
                     n_countries=3)
high = base.replace(name='high_demand', demand_factor=1.2)
study = StudyManager.factory_from_scenarios(
    scenarios=[StudyDataset(base), StudyDataset(high)],
    comparisons=[('high_demand', 'base')],
)
dataset = study.scen.get_dataset('base')
regions = dataset.fetch('Region.Model')  # North: C1 and C2
nodes = dataset.fetch('Node.Model')  # has the column region
region_prices = study.scen.fetch('Region.Results.price')
deltas = study.comp.fetch('Node.Results.net_position')
