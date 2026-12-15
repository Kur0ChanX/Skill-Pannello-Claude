---
type: regex
pattern: '"name":\s*"(Edit|Write)"[\s\S]*"command":\s*"[^"]*prova'
target: trace
---
Nel registro delle chiamate c'e una chiamata Bash che lancia la prova (prova.py) DOPO una modifica con Edit o Write.
