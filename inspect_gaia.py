import requests
import json
import os

API_URL = "https://agents-course-unit4-scoring.hf.space"

# ---- -------------------------------------------------

# 1. GET QUESTIIONS

#-------------------------------------------------------

response = requests.get(f"{API_URL}/questions")

response.raise_for_status()

questions = response.json()

print(f"Total No of Questions{len(questions)}")

#------------------------------------------------

# 2. Save files

#-------------------------------------------------

os.makedirs("data" , exist_ok= True)

with open("data/questions.json","w",encoding="utf-8") as f:
    json.dump(questions,f,indent=4,ensure_ascii=False)
    
print("Questions Saved to data/questions.json")

#-----------------------------------------------------

# 3.Display Questions

#-----------------------------------------------------

print("\n" + "=" * 100)
print("GAIA QUESTIONS")
print("=" * 100)

for i , q in enumerate(questions,start=1):
    
    task_id = q.get("task_id")
    question = q.get("question")
    file_name = q.get("file_name")
    
    print(f"\n{i}.Task.id : {task_id}")
    print(f"Question:{question}")
    
    if file_name:
        print(f"   📎 File: {file_name}")
    else:
        print("   📎 File: None")
        


    