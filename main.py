# from fastapi import FastAPI

# app = FastAPI()

# @app.get("/")
# async def root():
#     return{"message":"hello world"}


from setup.app_factory import create_app


app = create_app()