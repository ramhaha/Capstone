Build the Docker image:
```bash
docker build -t postgres-db -f Dockerfile .
```

Create a Docker volume and run the container
```bash
docker volume create postgres_data
docker run -d \
  --name postgres-db \
  -p 5432:5432 \
  -v postgres_data:/var/lib/postgresql/data \
  postgres-db
```

The database data is persisted in the Docker-managed `postgres_data` volume.

## Connection Details
- Host: localhost
- Port: 5432
- User: postgres
- Password: postgres
- Database: postgres

## Loading CSV Files

Use the `load_csv_to_postgres.py` script from the backend folder:
```bash
python load_csv_to_postgres.py aac_shelter_outcomes.csv localhost postgres postgres postgres
```
