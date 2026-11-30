# Ask the study what it holds before you analyze it
overview = study.describe_study()
print('describe_study() keys:', list(overview))
print('Datasets of the scenarios')
print(study.scen.describe_datasets()[['class', 'children']])

print('\nFlag specs on the Country layer')
flags = study.scen.describe_flags(layer='Country')
print(flags[['unit', 'availability']])
flag = 'Country.Results.price'
info = study.scen.flag_info(flag)
print(f'\nflag_info: {flag} in {info.unit}')
print(info.description.replace('. ', '.\n'))
print('\nMean price per scenario, from one fetch')
print(study.scen.fetch(flag).mean().unstack().round(1))
