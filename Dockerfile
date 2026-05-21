# base image
FROM python:3.10.10

# workdir
WORKDIR /app

# copy project file
COPY . /app

# install dependencies
RUN pip install -r requirements.txt

# port
EXPOSE 5000

# command
CMD ["python","./app.py"]