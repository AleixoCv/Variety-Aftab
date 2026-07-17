CREATE SCHEMA IF NOT EXISTS "dblp_200_objetos";

DROP TABLE IF EXISTS "dblp_200_objetos"."series";
DROP TABLE IF EXISTS "dblp_200_objetos"."isbn";
DROP TABLE IF EXISTS "dblp_200_objetos"."crossref";
DROP TABLE IF EXISTS "dblp_200_objetos"."ee";
DROP TABLE IF EXISTS "dblp_200_objetos"."school";
DROP TABLE IF EXISTS "dblp_200_objetos"."author";
DROP TABLE IF EXISTS "dblp_200_objetos"."main";

CREATE TABLE "dblp_200_objetos"."main" (
    "mongo_id" TEXT PRIMARY KEY,
    "key" TEXT,
    "booktitle" TEXT,
    "journal" TEXT,
    "mdate" TEXT,
    "number" TEXT,
    "pages" TEXT,
    "publisher" TEXT,
    "publtype" TEXT,
    "title" TEXT,
    "type" TEXT,
    "url" TEXT,
    "volume" TEXT,
    "year" TEXT
);

CREATE TABLE "dblp_200_objetos"."series" (
    "id" SERIAL PRIMARY KEY,
    "dblp_200_objetos_mongo_id" TEXT NOT NULL,
    FOREIGN KEY ("dblp_200_objetos_mongo_id") REFERENCES "dblp_200_objetos"."main"("mongo_id")
);

CREATE TABLE "dblp_200_objetos"."isbn" (
    "id" SERIAL PRIMARY KEY,
    "dblp_200_objetos_mongo_id" TEXT NOT NULL,
    FOREIGN KEY ("dblp_200_objetos_mongo_id") REFERENCES "dblp_200_objetos"."main"("mongo_id")
);

CREATE TABLE "dblp_200_objetos"."crossref" (
    "id" SERIAL PRIMARY KEY,
    "dblp_200_objetos_mongo_id" TEXT NOT NULL,
    FOREIGN KEY ("dblp_200_objetos_mongo_id") REFERENCES "dblp_200_objetos"."main"("mongo_id")
);

CREATE TABLE "dblp_200_objetos"."ee" (
    "id" SERIAL PRIMARY KEY,
    "dblp_200_objetos_mongo_id" TEXT NOT NULL,
    FOREIGN KEY ("dblp_200_objetos_mongo_id") REFERENCES "dblp_200_objetos"."main"("mongo_id")
);

CREATE TABLE "dblp_200_objetos"."school" (
    "id" SERIAL PRIMARY KEY,
    "dblp_200_objetos_mongo_id" TEXT NOT NULL,
    FOREIGN KEY ("dblp_200_objetos_mongo_id") REFERENCES "dblp_200_objetos"."main"("mongo_id")
);

CREATE TABLE "dblp_200_objetos"."author" (
    "id" SERIAL PRIMARY KEY,
    "dblp_200_objetos_mongo_id" TEXT NOT NULL,
    FOREIGN KEY ("dblp_200_objetos_mongo_id") REFERENCES "dblp_200_objetos"."main"("mongo_id")
);
