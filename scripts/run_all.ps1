$ErrorActionPreference = "Stop"

Write-Host "========================================"
Write-Host "INICIANDO REPLICAÇÃO DO FLUXO AFTAB ET AL."
Write-Host "========================================"

$MongoContainer = "tcc_mongo"
$PostgresContainer = "tcc_postgres"
$PostgresUser = "tcc"
$PostgresDb = "tcc_relacional"

function Test-ContainerRunning {
    param (
        [string]$ContainerName
    )

    $status = docker inspect -f "{{.State.Running}}" $ContainerName 2>$null

    if ($status -ne "true") {
        Write-Host "ERRO: O container $ContainerName não está rodando."
        Write-Host "Suba os containers antes de executar este script."
        exit 1
    }
}

Write-Host "`n[1/9] Verificando containers..."

Test-ContainerRunning $MongoContainer
Test-ContainerRunning $PostgresContainer

Write-Host "Containers ativos."

Write-Host "`n[2/9] Criando pastas de resultados..."

New-Item -ItemType Directory -Force -Path "results" | Out-Null
New-Item -ItemType Directory -Force -Path "results\raw_variety" | Out-Null
New-Item -ItemType Directory -Force -Path "results\json_schema" | Out-Null
New-Item -ItemType Directory -Force -Path "results\sql" | Out-Null

Write-Host "Pastas criadas."

Write-Host "`n[3/9] Copiando Variety para o container MongoDB..."

if (-not (Test-Path "tools\variety.js")) {
    Write-Host "ERRO: tools\variety.js não encontrado."
    Write-Host "Baixe o Variety antes de executar este script."
    exit 1
}

docker cp "tools\variety.js" "${MongoContainer}:/variety.js"

Write-Host "Variety copiado."

Write-Host "`n[4/9] Executando Variety nas coleções..."

$collections = @(
    "restaurants"
)

foreach ($collection in $collections) {
    Write-Host "Executando Variety em: $collection"

    docker exec $MongoContainer mongosh tcc_aftab --quiet --eval "var collection='$collection';" /variety.js |
        Out-File -Encoding utf8 "results\raw_variety\$collection.txt"
}

Write-Host "Execução do Variety concluída."

Write-Host "`n[5/9] Gerando JSON Schema intermediário..."

python ".\scripts\infer_schema.py"

Write-Host "Schemas intermediários gerados."

Write-Host "`n[6/9] Gerando comandos SQL para PostgreSQL..."

python ".\scripts\generate_tables.py"

Write-Host "Arquivos SQL gerados."

Write-Host "`n[7/9] Aplicando tabelas no PostgreSQL..."

$sqlFiles = Get-ChildItem -Path "results\sql" -Filter "*.sql"

if ($sqlFiles.Count -eq 0) {
    Write-Host "ERRO: Nenhum arquivo SQL encontrado em results\sql."
    exit 1
}

foreach ($file in $sqlFiles) {
    Write-Host "Aplicando: $($file.Name)"

    Get-Content $file.FullName | docker exec -i $PostgresContainer `
        psql -U $PostgresUser -d $PostgresDb
}

Write-Host "`nConferindo tabelas criadas..."

docker exec $PostgresContainer psql -U $PostgresUser -d $PostgresDb -c "\dt"

Write-Host "`n[8/9] Carregando dados do MongoDB para PostgreSQL..."

python ".\scripts\load_data.py"

if ($LASTEXITCODE -ne 0) {
    Write-Host "ERRO: A carga de dados falhou."
    exit 1
}

Write-Host "Carga de dados concluída."

Write-Host "`n[9/9] Exporantando os dados do mongo para csv..."

New-Item -ItemType Directory -Force -Path "results\exports" | Out-Null

docker exec tcc_postgres psql -U tcc -d tcc_relacional -c "\COPY (SELECT * FROM restaurants LIMIT 100) TO STDOUT WITH CSV HEADER" > results\exports\restaurants_sample.csv

Write-Host "`n========================================"
Write-Host "PROCESSO FINALIZADO COM SUCESSO"
Write-Host "========================================"
Write-Host "Resultados do Variety: results\raw_variety"
Write-Host "Schemas normalizados: results\normalized_schema"
Write-Host "SQL gerado: results\sql"