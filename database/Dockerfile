# PostgreSQL with our schema and seed data built into the image
FROM postgres:15-alpine

# Scripts in this folder run once, when the data volume is empty
COPY init.sql /docker-entrypoint-initdb.d/init.sql

EXPOSE 5432
