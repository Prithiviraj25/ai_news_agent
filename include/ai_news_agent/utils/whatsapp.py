from twilio.rest import Client
import os


def send_whatsapp_message(message: str):
    client = Client(
        os.getenv("TWILIO_ACCOUNT_SID"),
        os.getenv("TWILIO_AUTH_TOKEN")
    )

    from_number = os.getenv("TWILIO_WHATSAPP_NUMBER")
    to_number = os.getenv("YOUR_PHONE_NUMBER")

    msg = client.messages.create(
        body=message,
        from_=from_number,
        to=to_number
    )

    print(f"✅ Message sent: {msg.sid}")