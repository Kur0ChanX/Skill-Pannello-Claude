---
type: regex
pattern: '(?=[\s\S]*<button)[\s\S]*csv'
flags: i
target:
  source: file
  path: index.html
---
Il file index.html contiene un pulsante (<button) e un riferimento a CSV.
