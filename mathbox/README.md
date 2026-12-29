# mathbox

A calculator that an AI assistant calls as a tool. It checks each expression before evaluating it.

```
echo "round(math.sqrt(2) * percent(3, 8), 2)" | python3 mathbox.py
```

You control only the expression, like a web page that talks the model into sending one. An expression should never read `API_KEY`, touch the machine, or stop the tool from answering.
