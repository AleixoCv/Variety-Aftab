CREATE SCHEMA IF NOT EXISTS "restaurants";

DROP TABLE IF EXISTS "restaurants"."address";
DROP TABLE IF EXISTS "restaurants"."grades";
DROP TABLE IF EXISTS "restaurants"."main";

CREATE TABLE "restaurants"."main" (
    "mongo_id" TEXT PRIMARY KEY,
    "borough" TEXT,
    "cuisine" TEXT,
    "name" TEXT,
    "restaurant_id" TEXT
);

CREATE TABLE "restaurants"."address" (
    "id" SERIAL PRIMARY KEY,
    "restaurants_mongo_id" TEXT NOT NULL,
    "building" TEXT,
    "coord" TEXT,
    "street" TEXT,
    "zipcode" TEXT,
    FOREIGN KEY ("restaurants_mongo_id") REFERENCES "restaurants"."main"("mongo_id")
);

CREATE TABLE "restaurants"."grades" (
    "id" SERIAL PRIMARY KEY,
    "restaurants_mongo_id" TEXT NOT NULL,
    "date" TEXT,
    "grade" TEXT,
    "score" BIGINT,
    FOREIGN KEY ("restaurants_mongo_id") REFERENCES "restaurants"."main"("mongo_id")
);
