from mesqual import StudyManager
from mesqual.testing import DummyDataset, DummyScenario

base = DummyScenario(name='base', start='2024-01-08', days=7,
                     n_countries=3, n_nodes=6, n_lines=8)
high = base.replace(name='high_demand', demand_factor=1.2)
other = base.replace(name='other_seed', seed=1)
study = StudyManager.factory_from_scenarios(
    scenarios=[DummyDataset(s) for s in (base, high, other)],
    comparisons=[('high_demand', 'base'),
                 ('other_seed', 'base')],
)
