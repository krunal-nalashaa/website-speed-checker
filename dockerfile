FROM python:3.14-rc-slim

WORKDIR /app
RUN apt update && apt install -y build-essential clang llvm

COPY requirements.txt .
RUN pip3 install -r requirements.txt

# Copy the Python script
COPY . .

# Default command that will be overridden in compose
CMD ["python", "temp.py"]

