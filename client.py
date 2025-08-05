from rpc import RPCClient

client=RPCClient('0.0.0.0', 8080)

client.connect()

print(client.add(5,6))
print(client.sub(5,2))