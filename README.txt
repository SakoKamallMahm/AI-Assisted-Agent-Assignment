To start this application you will need a docker to start up redis:
    .\start-redis.ps1
To test the connection of docker:
    Test-NetConnection localhost -Port 6379
To start the application:
    uvicorn main:app --reload