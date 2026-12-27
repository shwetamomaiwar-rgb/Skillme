# Skillme
LLM tool-calling agent in Python (Groq) that looks up order status.
# Order Status Agent

LLM tool-calling agent in Python (Groq) that looks up order status.

## What is a tool call?
The model cannot run Python itself. We describe a function to it (name,
description, parameters). It replies with the function name and arguments.
Our code runs the function, sends the result back, and the model writes
the final answer.

Flow: question -> tool call -> Python runs it -> result sent back -> answer

## How to run
1. pip install groq python-dotenv
2. Get a free key at https://console.groq.com/keys
3. Create a .env file with: GROQ_API_KEY=your_key_here
4. python main.py "What's the status of order A123?"
5. python main.py "What's the status of order Z999?"
