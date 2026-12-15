import gymnasium as gym
from gymnasium import envs
import json

file = 'environments.txt'
d = dict()
for key,value in envs.registry.items():
    d[key]=value

# d_json = json.dumps(d)
# with open("data.json", "w", encoding="utf-8") as f:
#     json.dump(d, f, indent=4, ensure_ascii=False)

with open(file,'w') as f:
    for key,value in d.items():
        f.write(f"{d[key]},{'\n\n\n'}")