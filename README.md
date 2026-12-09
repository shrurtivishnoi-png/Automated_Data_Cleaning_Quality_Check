#import os
import shutil

project_dir = "/content/DataClean-Pro-GitHub"
os.makedirs(project_dir, exist_ok=True)

# Latest tested app copy
shutil.copy("/content/app_ai.py", f"{project_dir}/app.py")

# Requirements
requirements = """streamlit==1.68.0
pandas
numpy
openpyxl
google-genai>=2.34,<3
"""

with open(f"{project_dir}/requirements.txt", "w") as f:
    f.write(requirements)

# Protect API keys and private files
gitignore = """ .streamlit/secrets.toml
.streamlit/
.env
*.log
__pycache__/
*.pyc
.ipynb_checkpoints/
"""

with open(f"{project_dir}/.gitignore", "w") as f:
    f.write(gitignore.lstrip())

print("Project folder created successfully!")
print(os.listdir(project_dir))
