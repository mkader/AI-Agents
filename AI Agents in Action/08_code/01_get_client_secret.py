# get client ephemeral key
'''
curl -s -X POST https://api.openai.com/v1/realtime/sessions \
  -H "Authorization: Bearer $OPENAI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{ "model": "gpt-4o-realtime-preview-2025-06-03" }' | jq -r '.client_secret.value'
'''

import os, requests, json
from dotenv import load_dotenv

load_dotenv()

AZURE_OPENAI_ENDPOINT = os.environ["AZURE_OPENAI_ENDPOINT_LLM"].rstrip("/")  # e.g. https://<resource>.openai.azure.com
AZURE_OPENAI_API_KEY = os.environ["AZURE_OPENAI_API_KEY"]
DEPLOYMENT_NAME = "gpt-realtime-2.1-mini"

url = f"{AZURE_OPENAI_ENDPOINT}/openai/v1/realtime/client_secrets"
headers = {
    "api-key": AZURE_OPENAI_API_KEY,
    "Content-Type": "application/json",
}
payload = {
    "session": {
        "type": "realtime",
        "model": DEPLOYMENT_NAME,
    }
}

response = requests.post(url, headers=headers, json=payload, timeout=30)
response.raise_for_status()

client_secret = response.json()["value"]
print(client_secret)

'''
from openai import OpenAI

client = OpenAI(api_key="asddsds")  # or omit to use OPENAI_API_KEY env var

client_secret = client.realtime.client_secrets.create(
    session={
        "type": "realtime",
        "model": "gpt-realtime-2.1-mini",
    }
)

print(client_secret.value)
'''
