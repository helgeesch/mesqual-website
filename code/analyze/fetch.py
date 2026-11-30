# Same .fetch() call: any level, any flag type
flag = 'Country.Results.price'

print('All scenarios: one MultiIndex DataFrame')
print(study.scen.fetch(flag))

print('One scenario, model data')
print(study.scen.get_dataset('base').fetch('Country.Model'))

print('All comparisons (deltas): same interface')
print(study.comp.fetch(flag))

print('Scenarios and comparisons in one fetch')
print(study.scen_comp.fetch(flag))
