import os
for root, dirs, files in os.walk(r"D:\projects\Barok\barok\source\brava\data"):
    for f in files:
        print(os.path.join(root, f))
