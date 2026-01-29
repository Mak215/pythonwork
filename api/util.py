from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient
from azure.servicebus import ServiceBusClient, ServiceBusMessage


def getsecret(name):
    key_vault_url = "https://saucekv.vault.azure.net/"
    credential = DefaultAzureCredential()
    secret_client = SecretClient(vault_url=key_vault_url, credential=credential)
    secret = secret_client.get_secret(name)

    return secret.value


def sendmsg(msg):
    key = getsecret("SBPK")
    connstring = (f"Endpoint=sb://saucesb.servicebus.windows.net/;SharedAccessKeyName=RootManageSharedAccessKey;"
                  f"SharedAccessKey={key}")
    queuename = "orderofnotice"
    with ServiceBusClient.from_connection_string(connstring) as servicebus_client:
        sender = servicebus_client.get_queue_sender(queue_name=queuename)

        with sender:
            message = ServiceBusMessage(msg)
            sender.send_messages(message)


def completemsg():
    key = getsecret("SBPK")
    connstring = (f"Endpoint=sb://saucesb.servicebus.windows.net/;SharedAccessKeyName=RootManageSharedAccessKey;"
                  f"SharedAccessKey={key}")
    queuename = "orderofnotice"
    with ServiceBusClient.from_connection_string(connstring) as client:
        receiver = client.get_queue_receiver(queue_name=queuename)
        with receiver:
            for message in receiver:
                print(f"Received: {message}")
                receiver.complete_message(message)
                break
