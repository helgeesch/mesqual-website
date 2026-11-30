import shapely
from mesqual.enums import TopologyTypeEnum
from mesqual.flag import AreaLayer, ModelFlagSpec, TimeSeriesFlagSpec
from mesqual.testing import DummyDataset
from mesqual.testing.dataset import DummyInterpreter, DummyModelInterpreter
from mesqual.units import Units

REGION_OF_COUNTRY = {'C1': 'North', 'C2': 'North', 'C3': 'South'}

class StudyDataset(DummyDataset):
    """The synthetic platform with the additions of the study."""
