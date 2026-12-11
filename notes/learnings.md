API: A menu of things your app can do. Other programs "order" from it over HTTP.
Endpoint: One item on that menu, such as /health.
FastAPI: A Python tool to build those endpoints quickly.
Docker:	Packs your app plus everything it needs into a box, so it runs the same on every computer.
Image vs container:	An image is the recipe. A container is the dish made from it, running.
docker-compose:	One file that starts several containers together (your app and the database).
PostgreSQL:	A popular database that stores data in tables.
pgvector: A Postgres add-on that stores embeddings and finds "similar meaning" items. You'll learn embeddings on Day 3.
.env file: A private file for passwords and keys. Never upload it to GitHub.