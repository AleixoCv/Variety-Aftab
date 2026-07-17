$ErrorActionPreference = "Stop"

$SQL_DIR = "results\sql_normalized"
$CONTAINER_NAME = "tcc_postgres"
$POSTGRES_USER = "tcc"
$POSTGRES_DB = "tcc_relacional"

if (-not (Test-Path $SQL_DIR)) {
    Write-Host "Pasta $SQL_DIR não encontrada."
    exit 1
}

$sqlFiles = Get-ChildItem -Path $SQL_DIR -Filter "*.sql"

if ($sqlFiles.Count -eq 0) {
    Write-Host "Nenhum arquivo .sql encontrado em $SQL_DIR."
    exit 1
}

Write-Host "Aplicando arquivos SQL normalizados no PostgreSQL..."

foreach ($file in $sqlFiles) {
    Write-Host "Aplicando $($file.Name)..."

    Get-Content $file.FullName | docker exec -i $CONTAINER_NAME `
        psql -U $POSTGRES_USER -d $POSTGRES_DB
}

Write-Host "Tabelas normalizadas aplicadas com sucesso."