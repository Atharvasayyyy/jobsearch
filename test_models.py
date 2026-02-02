import os, requests, json
from dotenv import load_dotenv

load_dotenv()
key = os.getenv('OPENROUTER_API_KEY')
base = 'https://openrouter.ai/api/v1'
headers = {'Authorization': f'Bearer {key}', 'Content-Type': 'application/json'}

test_models = [
    'qwen/qwen3-next-80b-a3b-instruct:free',
    'arcee-ai/trinity-large-preview:free',
    'upstage/solar-pro-3:free',
    'liquid/lfm-2.5-1.2b-instruct:free',
]

print("Testing free models...\n")
working_models = []

for model in test_models:
    try:
        payload = {'model': model, 'messages': [{'role': 'user', 'content': 'Say hello'}]}
        r = requests.post(f'{base}/chat/completions', headers=headers, json=payload, timeout=20)
        
        if r.status_code == 200:
            data = r.json()
            msg = data.get('choices', [{}])[0].get('message', {}).get('content', '')
            if msg:
                print(f"✓ {model}: WORKS")
                working_models.append(model)
            else:
                print(f"✗ {model}: No content")
        else:
            error = r.json().get('error', {}).get('message', r.text[:100])
            print(f"✗ {model}: {r.status_code} - {error[:80]}")
    except Exception as e:
        print(f"✗ {model}: {str(e)[:80]}")

print(f"\n\nWorking models: {len(working_models)}")
if working_models:
    print(f"Best choice: {working_models[0]}")
