from mesqual.datasets import (
    Dataset, PlatformDataset, SourceInventory)

class CsvInterpreter(Dataset):
    """Base of the interpreters of CsvDataset."""

class CsvDataset(PlatformDataset):
    """One run of the tool: a folder of CSV files."""
    def build_source_inventory(self) -> SourceInventory: ...
    @classmethod
    def get_child_dataset_type(cls): return CsvInterpreter
@CsvDataset.register_interpreter
class CsvFileInterpreter(CsvInterpreter):
    flag_specs = ()  # one spec per flag: name, unit, index
    def _fetch(self, flag, effective_config, **params): ...
