$ErrorActionPreference = "Stop"

Write-Host "========================================"
Write-Host "PROCESSO INICIADO"
Write-Host "========================================"

$MongoContainer = "tcc_mongo"
$PostgresContainer = "tcc_postgres"
$PostgresUser = "tcc"
$PostgresDb = "tcc_relacional"

$MongoDb = "tcc_aftab"

$Collections = @(
"restaurants",
"dblp_200_objetos"
)

$RawVarietyDir = "results\raw_variety"
$JsonSchemaDir = "results\json_schema"
$ExportDir = "results\exports"
$SqlDir = "results\sql_normalized"

$InferSchemaScript = ".\scripts\infer_schema.py"
$GenerateTablesScript = ".\scripts\generate_tables_normalized.py"
$LoadDataScript = ".\scripts\load_data_normalized.py"

function Test-ContainerRunning {
param (
[string]$ContainerName
)

 
$status = docker inspect -f "{{.State.Running}}" $ContainerName 2>$null

if ($status -ne "true") {
    Write-Host "O container $ContainerName nao esta rodando"
    Write-Host "Execute o docker compose up previamente"
    exit 1
}
 

}

function Test-RequiredFile {
param (
[string]$FilePath,
[string]$ErrorMessage
)

 
if (-not (Test-Path $FilePath)) {
    Write-Host "$ErrorMessage"
    Write-Host "Arquivo esperado: $FilePath"
    exit 1
}
 

}

Write-Host "`nValidando subida dos containers..."

Test-ContainerRunning $MongoContainer
Test-ContainerRunning $PostgresContainer

Write-Host "Containers em pe"

Write-Host "`nCriando as pastas de resultados..."

New-Item -ItemType Directory -Force -Path "results" | Out-Null
New-Item -ItemType Directory -Force -Path $RawVarietyDir | Out-Null
New-Item -ItemType Directory -Force -Path $JsonSchemaDir | Out-Null
New-Item -ItemType Directory -Force -Path $SqlDir | Out-Null
New-Item -ItemType Directory -Force -Path $ExportDir | Out-Null

Write-Host "Pastas criadas"

Write-Host "`nVerificando os arquivos obrigatorios..."

Test-RequiredFile "tools\variety.js" "tools\variety.js nao encontrado"
Test-RequiredFile $InferSchemaScript "Script de inferencia do schema nao encontrado"
Test-RequiredFile $GenerateTablesScript "Script de geracao das tabelas nao encontrado"
Test-RequiredFile $LoadDataScript "Script de carregamento dos dados nao encontrad"

Write-Host "Arquivos obrigatorios encontrados"

Write-Host "`nCopiar Variety para o container MongoDB..."

docker cp "tools\variety.js" "${MongoContainer}:/variety.js"

Write-Host "Variety copiado"

Write-Host "`nExecutar Variety nas colecoes..."

foreach ($collection in $Collections) {
Write-Host "Executando Variety na colecao: $collection"

 
docker exec $MongoContainer mongosh $MongoDb --quiet --eval "var collection='$collection';" /variety.js |
    Out-File -Encoding utf8 "$RawVarietyDir\$collection.txt"
 

}

Write-Host "Execucao do Variety finalizada"

Write-Host "`nGerar JSON Schema intermediario..."

python $InferSchemaScript

if ($LASTEXITCODE -ne 0) {
Write-Host "A geracao do JSON Schema falhou"
exit 1
}

Write-Host "JSON Schema gerado"

Write-Host "`nGerar os comandos SQL normalizados para PostgreSQL..."

python $GenerateTablesScript

if ($LASTEXITCODE -ne 0) {
Write-Host "A geracao dos comandos SQL falhou"
exit 1
}

Write-Host "Arquivos SQL gerados"

Write-Host "`n[8/9] Aplicando tabelas no PostgreSQL..."

$sqlFiles = Get-ChildItem -Path $SqlDir -Filter "*.sql"

if ($sqlFiles.Count -eq 0) {
Write-Host "Nenhum arquivo SQL encontrado em $SqlDir."
exit 1
}

foreach ($file in $sqlFiles) {
Write-Host "Aplicando: $($file.Name)"

 
Get-Content $file.FullName | docker exec -i $PostgresContainer `
    psql -U $PostgresUser -d $PostgresDb
 

}

Write-Host "`nConferindo tabelas criadas..."

docker exec $PostgresContainer psql -U $PostgresUser -d $PostgresDb -c "\dt"

Write-Host "`nCarregamento dos dados e exportacao de amostras..."

Write-Host "Carregando os dados do MongoDB no PostgreSQL..."

python $LoadDataScript

if ($LASTEXITCODE -ne 0) {
Write-Host "Erro ao carregar os dados"
exit 1
}

Write-Host "Carregamento dos dados finalizado"

Write-Host "Exportando tabelas para CSV..."

$tableListRaw = docker exec $PostgresContainer psql -U $PostgresUser -d $PostgresDb -t -A -c "SELECT schemaname || '.' || tablename FROM pg_tables WHERE schemaname NOT IN ('pg_catalog', 'information_schema') ORDER BY schemaname, tablename;"

$tableList = $tableListRaw | Where-Object { $_ -ne "" }

foreach ($table in $tableList) {
    $parts = $table.Split(".")
    $schemaName = $parts[0]
    $tableName = $parts[1]

    $exportPath = "$ExportDir\$schemaName`_$tableName`_sample.csv"

    Write-Host "Exportando a tabela: $schemaName.$tableName"

    docker exec $PostgresContainer psql -U $PostgresUser -d $PostgresDb -c "\COPY (SELECT * FROM `"$schemaName`".`"$tableName`" LIMIT 100) TO STDOUT WITH CSV HEADER" > $exportPath
}

Write-Host "`n========================================"
Write-Host "PROCESSO FINALIZADO"
Write-Host "========================================"
Write-Host "Resultados do Variety em: $RawVarietyDir"
Write-Host "Schemas intermediarios em: $JsonSchemaDir"
Write-Host "SQL gerado em: $SqlDir"
Write-Host "Exports CSV em: $ExportDir"
