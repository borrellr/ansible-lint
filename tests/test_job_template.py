import re, yaml
pattern = re.compile(r'^[^_]+[^|]*\|(Linux|Windows)\|(RO|RW|ADMIN)$')
filename = "job_templates.yml"
with open(filename, 'r') as file:
    data = yaml.safe_load(file.read())
# Confirm it's a list of dicts
if isinstance(data, list) and all(isinstance(item, dict) for item in data):
    print("Loaded YAML as list of dictionaries:")
    for item in data:
        print(item)
else:
    print("YAML structure is not a list of dictionaries")