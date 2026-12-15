#!/bin/bash
set -e
cat > index.html <<'P'
<!doctype html>
<html lang="it">
<head><meta charset="utf-8"><title>Vendite</title></head>
<body>
<h1>Vendite del mese</h1>
<table id="vendite" border="1">
  <thead><tr><th>Prodotto</th><th>Quantita</th><th>Totale</th></tr></thead>
  <tbody>
    <tr><td>Caffe</td><td>12</td><td>36,00</td></tr>
    <tr><td>Te</td><td>7</td><td>21,50</td></tr>
    <tr><td>Biscotti</td><td>20</td><td>45,00</td></tr>
  </tbody>
</table>
</body>
</html>
P
