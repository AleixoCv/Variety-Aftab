$ErrorActionPreference = "Stop"

New-Item -ItemType Directory -Force -Path "results" | Out-Null

$DB_NAME = "tcc_aftab"
$HOST_NAME = "localhost"
$PORT = "27017"

Write-Host "Executando Variety no dataset Restaurants..."
variety "$DB_NAME/restaurants" `
  --host $HOST_NAME `
  --port $PORT `
  --outputFormat=json `
  --quiet | Out-File -Encoding utf8 "results\raw_variety\restaurants_schema.json"

Write-Host "Análises concluídas. Resultados salvos em /results/raw_variety."