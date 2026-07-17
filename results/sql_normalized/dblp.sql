CREATE SCHEMA IF NOT EXISTS "dblp";

DROP TABLE IF EXISTS "dblp"."cite";
DROP TABLE IF EXISTS "dblp"."series";
DROP TABLE IF EXISTS "dblp"."isbn";
DROP TABLE IF EXISTS "dblp"."editor";
DROP TABLE IF EXISTS "dblp"."crossref";
DROP TABLE IF EXISTS "dblp"."ee";
DROP TABLE IF EXISTS "dblp"."url";
DROP TABLE IF EXISTS "dblp"."note";
DROP TABLE IF EXISTS "dblp"."cdrom";
DROP TABLE IF EXISTS "dblp"."author";
DROP TABLE IF EXISTS "dblp"."school";
DROP TABLE IF EXISTS "dblp"."year";
DROP TABLE IF EXISTS "dblp"."main";

CREATE TABLE "dblp"."main" (
    "mongo_id" TEXT PRIMARY KEY,
    "key" TEXT,
    "booktitle" TEXT,
    "chapter" TEXT,
    "journal" TEXT,
    "mdate" TEXT,
    "month" TEXT,
    "number" TEXT,
    "pages" TEXT,
    "publisher" TEXT,
    "publtype" TEXT,
    "title" TEXT,
    "type" TEXT,
    "volume" TEXT
);

CREATE TABLE "dblp"."cite" (
    "id" SERIAL PRIMARY KEY,
    "dblp_mongo_id" TEXT NOT NULL,
    FOREIGN KEY ("dblp_mongo_id") REFERENCES "dblp"."main"("mongo_id")
);

CREATE TABLE "dblp"."series" (
    "id" SERIAL PRIMARY KEY,
    "dblp_mongo_id" TEXT NOT NULL,
    FOREIGN KEY ("dblp_mongo_id") REFERENCES "dblp"."main"("mongo_id")
);

CREATE TABLE "dblp"."isbn" (
    "id" SERIAL PRIMARY KEY,
    "dblp_mongo_id" TEXT NOT NULL,
    FOREIGN KEY ("dblp_mongo_id") REFERENCES "dblp"."main"("mongo_id")
);

CREATE TABLE "dblp"."editor" (
    "id" SERIAL PRIMARY KEY,
    "dblp_mongo_id" TEXT NOT NULL,
    FOREIGN KEY ("dblp_mongo_id") REFERENCES "dblp"."main"("mongo_id")
);

CREATE TABLE "dblp"."crossref" (
    "id" SERIAL PRIMARY KEY,
    "dblp_mongo_id" TEXT NOT NULL,
    FOREIGN KEY ("dblp_mongo_id") REFERENCES "dblp"."main"("mongo_id")
);

CREATE TABLE "dblp"."ee" (
    "id" SERIAL PRIMARY KEY,
    "dblp_mongo_id" TEXT NOT NULL,
    FOREIGN KEY ("dblp_mongo_id") REFERENCES "dblp"."main"("mongo_id")
);

CREATE TABLE "dblp"."url" (
    "id" SERIAL PRIMARY KEY,
    "dblp_mongo_id" TEXT NOT NULL,
    FOREIGN KEY ("dblp_mongo_id") REFERENCES "dblp"."main"("mongo_id")
);

CREATE TABLE "dblp"."note" (
    "id" SERIAL PRIMARY KEY,
    "dblp_mongo_id" TEXT NOT NULL,
    FOREIGN KEY ("dblp_mongo_id") REFERENCES "dblp"."main"("mongo_id")
);

CREATE TABLE "dblp"."cdrom" (
    "id" SERIAL PRIMARY KEY,
    "dblp_mongo_id" TEXT NOT NULL,
    FOREIGN KEY ("dblp_mongo_id") REFERENCES "dblp"."main"("mongo_id")
);

CREATE TABLE "dblp"."author" (
    "id" SERIAL PRIMARY KEY,
    "dblp_mongo_id" TEXT NOT NULL,
    FOREIGN KEY ("dblp_mongo_id") REFERENCES "dblp"."main"("mongo_id")
);

CREATE TABLE "dblp"."school" (
    "id" SERIAL PRIMARY KEY,
    "dblp_mongo_id" TEXT NOT NULL,
    FOREIGN KEY ("dblp_mongo_id") REFERENCES "dblp"."main"("mongo_id")
);

CREATE TABLE "dblp"."year" (
    "id" SERIAL PRIMARY KEY,
    "dblp_mongo_id" TEXT NOT NULL,
    FOREIGN KEY ("dblp_mongo_id") REFERENCES "dblp"."main"("mongo_id")
);
