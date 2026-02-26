from fastapi import FastAPI
import pika
import json

app = FastAPI()

@app.post("/log")
def create_log(message: str):
    # 1. Connect to RabbitMQ (Service name 'rabbitmq' from docker-compose)
    connection = pika.BlockingConnection(pika.ConnectionParameters(host='rabbitmq'))
    channel = connection.channel()
    
    # 2. Ensure the 'log_queue' exists
    channel.queue_declare(queue='log_queue', durable=True)

    # 3. Prepare the data
    payload = {"log_msg": message}
    
    # 4. Enqueue the message (Hand it to the messenger)
    channel.basic_publish(
        exchange='',
        routing_key='log_queue',
        body=json.dumps(payload),
        properties=pika.BasicProperties(delivery_mode=2) # Makes message stay if RabbitMQ restarts
    )
    
    connection.close()
    
    return {"status": "Accepted", "message": "Log sent to queue"}