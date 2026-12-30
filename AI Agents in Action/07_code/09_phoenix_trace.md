```
from phoenix.otel import register
from dotenv import load_dotenv

load_dotenv()

tracer_provider = register(
  project_name="agents",
  batch=True
)

tracer = tracer_provider.get_tracer(__name__)

@tracer.chain
def my_function(input: str) -> str:
    # Your logic here
    return f"Processed: {input}"

my_function("hello world")
```

<img width="1000" height="500" alt="image" src="https://github.com/user-attachments/assets/96918c8b-e417-4ec6-b910-dd25a4bef6d0" />
