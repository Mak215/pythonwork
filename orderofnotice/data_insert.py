import json
from tqdm import tqdm
from azure.cosmos import CosmosClient, PartitionKey


cosmos_uri = "https://saucedb.documents.azure.com:443/"
cosmos_key = "6D13IomNelfzLu9sI3cOhAfoa1CS7AZPoob1jA4O52mN0upQg8yvZGO8Z1FrbjTz92BVRh1RctQlACDbHWYNiw=="
database_name = "alpha"
container_name = "woon"


client = CosmosClient(cosmos_uri, cosmos_key)
database = client.get_database_client(database_name)
containers = list(database.list_containers())
partition_key_path = "/type"
container = database.create_container_if_not_exists(
    id=container_name,
    partition_key=PartitionKey(path=partition_key_path),
)
with open('final_updated.json') as f:
    data = json.load(f)

for item in tqdm(data, desc='Inserting data into CosmosDB'):
    item['id'] = item['Bk-Pg']
    item['type'] = item['Type']
    container.upsert_item(item)
