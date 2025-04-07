# Toy Telehealth App (for Interviews)

This is a toy telehealth application showcasing multiple services (Python Flask API, C# microservice, React frontend, Postgres DB). **It is intentionally riddled with bugs**—some trivial, some subtle, some that involve cross-service interactions. The goal is for a candidate to clone this repo, run the system locally (using Docker Compose), and fix the bugs. Each bug is associated with at least one failing test.

## Prerequisites

- Docker and Docker Compose installed locally.

## Setup & Run

1. **Clone** this repository.
2. From the project root, run:
   ```bash
   docker compose up --build
   ```


## Testing

### Python tests:
Inside the backend-py container:
   ```bash
   docker compose exec backend-py pytest
   ```
   
   
### C# tests: 
Inside the microservice-csharp container:
   ```bash
   docker compose exec microservice-csharp dotnet test
   ```
### React tests:
Inside the frontend-react container:
   ```bash
   docker compose exec frontend-react npm test
   ```


## TODOs
 * ensure testing works
 * rewrite into an app that _could_ work end-to-end (select provider, put in timestamp, return availability)
 * need to seed data into postgres
 * C# needs to actually check availablility
 * race conditions in microservice interaction? Esp. if there's an endpoint to _modify_ availability. ensure locking isn't done correctly
 * could this all be put into an online IDE and just cloned there?