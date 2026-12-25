import datetime
import os

today = datetime.date.today().strftime("%Y_%m_%d")
folder = "daily-java"
os.makedirs(folder, exist_ok=True)

class_name = f"DailyCode_{today}"
file_path = os.path.join(folder, f"{class_name}.java")

java_code = f"""public class {class_name} {{
    public static void main(String[] args) {{
        System.out.println("Daily Java commit for {today}");
    }}
}}
"""

with open(file_path, "w") as f:
    f.write(java_code)

print(f"Created {file_path}")
