import os
import pika
import json
import time
import requests

def send_email_notification(task_data):
    webhook_url = os.environ.get('WEBHOOK_URL')
    
    email_payload = {
        'task_id': task_data.get('id'),
        'title': task_data.get('title'),
        'description': task_data.get('description'),
        'status': 'completada',
        'message': f"La tarea '{task_data.get('title')}' ha sido completada."
    }
    
    try:
        response = requests.post(webhook_url, json=email_payload, timeout=5)
        response.raise_for_status()
        print(f" [✓] Email enviado para tarea ID={task_data.get('id')} (Status: {response.status_code})", flush=True)
    except requests.exceptions.RequestException as e:
        print(f" [✗] Error al enviar email para tarea ID={task_data.get('id')}: {str(e)}", flush=True)

def main():
    rabbitmq_url = os.environ.get('RABBITMQ_URL')
    connection = None

    while not connection:
        try:
            connection = pika.BlockingConnection(pika.URLParameters(rabbitmq_url))
            print("Notifier: Conectado a RabbitMQ.", flush=True)
        except pika.exceptions.AMQPConnectionError:
            print("Notifier: Esperando a RabbitMQ...", flush=True)
            time.sleep(5)

    channel = connection.channel()
    
    # Asegurar que la cola tiene los mismos argumentos que en el productor (web/app.py)
    args = {'x-dead-letter-exchange': 'dlx'}
    channel.queue_declare(queue='task_completed', durable=True, arguments=args)

    def callback_task_completed(ch, method, properties, body):
        try:
            task_data = json.loads(body)
        except json.JSONDecodeError:
            print(f" [!] Mensaje no es JSON válido: {body}", flush=True)
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
            return

        print(f" [📧] Notificación recibida para tarea ID={task_data.get('id')}, Título='{task_data.get('title')}'", flush=True)
        send_email_notification(task_data)
        ch.basic_ack(delivery_tag=method.delivery_tag)

    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue='task_completed', on_message_callback=callback_task_completed)

    print(' [*] Notifier esperando mensajes. Para salir presione CTRL+C', flush=True)
    channel.start_consuming()

if __name__ == '__main__':
    import sys
    try:
        main()
    except KeyboardInterrupt:
        print('Notifier interrumpido')
        try:
            sys.exit(0)
        except SystemExit:
            os._exit(0)
