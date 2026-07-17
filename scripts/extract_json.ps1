$arquivoOrigem = ".\datasets\dblp.json"

$arquivoDestino = ".\datasets\dblp_200_objetos.json"

$quantidade = 200

$json = Get-Content $arquivoOrigem -Raw | ConvertFrom-Json

$json |
    Select-Object -First $quantidade |
    ConvertTo-Json -Depth 100 |
    Set-Content $arquivoDestino -Encoding UTF8

Write-Host "Os $quantidade primeiros objetos foram salvos em: $arquivoDestino"