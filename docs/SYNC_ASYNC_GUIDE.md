"""
LLM Adapter API Documentation - Sync vs Async Explained

SIMPLE EXPLANATION OF SYNC AND ASYNC
=====================================

SYNCHRONOUS (invoke, stream, cleanup)
-------------------------------------
✅ PROS:
  • Simple to use - just call the function and wait
  • Easy to understand - code runs top to bottom
  • Good for simple scripts and quick tests
  • Less code complexity
  • Works everywhere

❌ CONS:
  • BLOCKING - program stops and waits for response
  • Slow - can't do other things while waiting
  • Bad for web apps - ties up server resources
  • Can't handle many requests at once
  • Makes UI freeze

EXAMPLE (Sync - BLOCKING):
  response = client.invoke("What is AI?")  # Program waits here...
  print(response)
  # If response takes 5 seconds, everything stops for 5 seconds


ASYNCHRONOUS (ainvoke, astream, acleanup)
------------------------------------------
✅ PROS:
  • NON-BLOCKING - program keeps running
  • Fast - can do multiple things at once
  • Great for web apps and APIs
  • Can handle many requests simultaneously
  • Smooth UI - no freezing
  • Better resource usage
  • Modern Python (async/await syntax)

❌ CONS:
  • More complex syntax
  • Need to understand async/await
  • Can't use regular blocking functions
  • Debugging is harder
  • Need asyncio or async framework
  • More code to write

EXAMPLE (Async - NON-BLOCKING):
  response = await client.ainvoke("What is AI?")  # Program continues...
  # Other code can run while waiting for response
  print(response)
  # Can do 100 requests at the same time without blocking


WHEN TO USE WHAT
================

USE SYNC (invoke, stream, cleanup) WHEN:
  • Writing simple scripts or tests
  • Building command-line tools
  • Quick one-off operations
  • Don't care about latency
  • Running on local machine
  • Learning and experimenting

USE ASYNC (ainvoke, astream, acleanup) WHEN:
  • Building web applications (Flask, FastAPI, Django)
  • Creating APIs or microservices
  • Handling multiple concurrent requests
  • Building chatbots or real-time systems
  • Integrating with async frameworks
  • Performance is important
  • Need responsiveness


QUICK REFERENCE
===============

SYNC API:
---------
client = get_llm_client()

# Single text generation
response = client.invoke("Your question")
print(response)

# Stream text piece by piece
for chunk in client.stream("Your question"):
    print(chunk, end="")

# Cleanup when done
client.cleanup()

# Or use context manager (auto cleanup)
with get_llm_client() as client:
    response = client.invoke("Your question")


ASYNC API:
----------
client = get_llm_client()

# Single text generation (non-blocking)
response = await client.ainvoke("Your question")
print(response)

# Stream text piece by piece (non-blocking)
async for chunk in client.astream("Your question"):
    print(chunk, end="")

# Cleanup when done
await client.acleanup()

# Or use async context manager (auto cleanup)
async with get_llm_client() as client:
    response = await client.ainvoke("Your question")


BACKWARD COMPATIBILITY
======================

All adapters still support the old "generate()" method:
  response = client.generate("Your question")  # Still works!

This calls invoke() under the hood, so it's equivalent to:
  response = client.invoke("Your question")


REAL WORLD EXAMPLES
===================

SYNC EXAMPLE - Simple CLI Tool:
```python
from src.factories import get_llm_client

def main():
    client = get_llm_client()

    while True:
        question = input("Ask me: ")
        response = client.invoke(question)
        print(f"Answer: {response}\n")

    client.cleanup()

if __name__ == "__main__":
    main()
```


ASYNC EXAMPLE - Web API (FastAPI):
```python
from fastapi import FastAPI
from src.factories import get_llm_client

app = FastAPI()
client = get_llm_client()

@app.post("/ask")
async def ask_question(question: str):
    response = await client.ainvoke(question)
    return {"answer": response}

@app.get("/stream")
async def stream_answer(question: str):
    async def event_generator():
        async for chunk in client.astream(question):
            yield chunk

    return event_generator()
```


MIXED SYNC/ASYNC EXAMPLE - CLI with streaming:
```python
from src.factories import get_llm_client

def main():
    client = get_llm_client()

    question = "Tell me about Python"
    print("Response: ", end="", flush=True)

    for chunk in client.stream(question):
        print(chunk, end="", flush=True)

    print()
    client.cleanup()

if __name__ == "__main__":
    main()
```


ASYNC STREAMING EXAMPLE - Process multiple requests:
```python
import asyncio
from src.factories import get_llm_client

async def process_question(question):
    client = get_llm_client()
    response = await client.ainvoke(question)
    print(f"Q: {question} -> A: {response[:50]}...")

async def main():
    questions = [
        "What is AI?",
        "What is Python?",
        "What is async?",
    ]

    # Process all 3 questions at the same time!
    await asyncio.gather(*[process_question(q) for q in questions])

if __name__ == "__main__":
    asyncio.run(main())
```


CONTEXT MANAGERS (Auto Cleanup)
================================

Sync context manager:
```python
with get_llm_client() as client:
    response = client.invoke("Question")
    # Cleanup happens automatically when exiting the with block
```

Async context manager:
```python
async with get_llm_client() as client:
    response = await client.ainvoke("Question")
    # Cleanup happens automatically when exiting the async with block
```


PROPERTIES
==========

All adapters have two properties:

sync property: bool
  - True if the adapter supports synchronous operations
  - Currently: True for both Groq and Ollama

async_mode property: bool
  - True if the adapter supports asynchronous operations
  - Currently: True for both Groq and Ollama

Check these before using an adapter:
```python
client = get_llm_client()
print(f"Supports sync: {client.sync}")
print(f"Supports async: {client.async_mode}")
```


PERFORMANCE COMPARISON
======================

Making 10 requests to LLM (each takes 2 seconds):

SYNC (Sequential):
  Time: 2s + 2s + 2s + ... = 20 seconds total

ASYNC (Concurrent):
  Time: ~2 seconds total (all at the same time!)

That's 10x faster for concurrent requests!


ERROR HANDLING
==============

Sync:
```python
try:
    response = client.invoke("Question")
except Exception as e:
    print(f"Error: {e}")
finally:
    client.cleanup()
```

Async:
```python
try:
    response = await client.ainvoke("Question")
except Exception as e:
    print(f"Error: {e}")
finally:
    await client.acleanup()
```

Or use context managers for automatic cleanup:
```python
try:
    with get_llm_client() as client:
        response = client.invoke("Question")
except Exception as e:
    print(f"Error: {e}")
    # Cleanup still happens automatically
```
"""

# This is a documentation file explaining the sync/async API
# Read this file to understand when and how to use synchronous vs asynchronous methods
