Write-Host "Importando dataset Restaurants..."
docker exec tcc_mongo mongoimport --db tcc_aftab --collection restaurants --file /datasets/restaurants.json --jsonArray --drop

docker exec tcc_mongo mongoimport --db tcc_aftab --collection dblp_200_objetos --file /datasets/dblp_200_objetos.json --jsonArray --drop


Write-Host "Importação concluída."