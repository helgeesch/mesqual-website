# Illustrative: no mesqual 2.0 package for PyPSA is released
import pypsa
from mesqual import StudyManager
from mesqual_pypsa import PyPSADataset

study = StudyManager.factory_from_scenarios(
    scenarios=[
        PyPSADataset(pypsa.Network(f'{scen}.nc'), name=scen)
        for scen in ['base', 'high_res', 'low_res']
    ],
    comparisons=[('high_res', 'base'), ('low_res', 'base')],
)
