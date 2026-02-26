import pika
import json
import time
from database import SessionLocal, LogEntry, Base, engine

# 1. Create the table in Postgres if it doesn't exist yet
Base.metadata.create_all(bind=engine)

def save_to_db(msg_content):
    # Start a conversation (session) with the database
    db = SessionLocal()
    try:
        new_log = LogEntry(message=msg_content)
        db.add(new_log)
        db.commit() # This is the "Commit" part of ACID
        print(f" [Worker] Successfully saved to Postgres: {msg_content}")
    except Exception as e:
        print(f" [Worker] Error saving to DB: {e}")
        db.rollback() # If it fails, undo everything (Safety!)
    finally:
        db.close()

def on_message_received(ch, method, properties, body):
    data = json.loads(body)
    log_text = data.get("log_msg")
    
    print(f" [Worker] Received from RabbitMQ: {log_text}")
    
    # 2. Save it permanently
    save_to_db(log_text)
    
    # 3. Tell RabbitMQ the job is done
    ch.basic_ack(delivery_tag=method.delivery_tag)

# 4. Connect to RabbitMQ (Using 'rabbitmq' service name)
connection = pika.BlockingConnection(pika.ConnectionParameters(host='rabbitmq'))
channel = connection.channel()
channel.queue_declare(queue='log_queue', durable=True)

# Don't give a worker more than one message at a time (Fair Dispatch)
channel.basic_qos(prefetch_count=1)

channel.basic_consume(queue='log_queue', on_message_callback=on_message_received)

print(' [*] Worker is waiting for logs. To exit press CTRL+C')
channel.start_consuming()