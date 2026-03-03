from app.core.celery_app import celery_app
from celery.utils.log import get_task_logger

logger = get_task_logger(__name__)

@celery_app.task(name="app.worker.send_order_confirmation_email")
def send_order_confirmation_email(user_id: str, order_id: str):
    """
    Mock sending an email using Celery
    In a real app, you would integrate a service like SendGrid, AWS SES, etc.
    """
    logger.info(f"Sending order confirmation email to User ID {user_id} for Order ID {order_id}")
    # Simulate work
    import time
    time.sleep(2)
    logger.info("Email sent successfully!")
    return True
