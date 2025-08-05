import socket
import json
import inspect
from threading import Thread

SIZE=1024

class RPCServer:
    def __init__(self, host:str='0.0.0.0', port:int=8080):
        self.host=host
        self.port=port
        self.address=(host, port)
        self._methods={} #store register funtions in a dictionary object

    def register_method(self, function):
        try:
            self._methods.update({function.__name__:function})
        except:
            raise Exception('A non function object has been passed into RPCServer.registerMethod(self, function)')
        
    
    def register_instance(self, instance):
        try:
            for function_name, function in inspect.getmembers(instance, predicate=inspect.ismethod):
                if not function_name.startswith('__'):
                    self._methods.update({function_name:function})
        except:
            raise Exception('A non class object has been passed into RPCServer.register_instance(self, instance)')
        
    def __handle__(self, client:socket.socket, address:tuple):
        print(f"Managing request from {address}.")

        while True:
            try:
                function_name, args, kwargs=json.loads(client.recv(SIZE).decode())
            except:
                print(f"! Client {address} disconnected.")
                break
            print(f"> {address} : {function_name}({args})")

            try:
                response=self._methods[function_name](*args, **kwargs)
                client.sendall(json.dumps(response).encode())
            except Exception as e:
                # send back excepton if function calledby client isnot registered
                client.sendall(json.dumps(str(e)).encode())
        print(f"Completed requests from {address}")
        client.close()
    
    # handle multiple lients at the same time
    def run(self):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.bind(self.address)
            sock.listen()

            print(f'+ Server {self.address} running')

            while True:
                try:
                    client, address=sock.accept()
                    Thread(target=self.__handle__, args=[client, address]).start()
                
                except KeyboardInterrupt:
                    print(f"- Server {self.address} interrupted")
                    break


# for RPC Client
class RPCClient:
    def __init__(self, host:str='localhost', port:int=8080):
        self.__sock=None
        self.__address=(host, port)
    
    def connect(self):
        try:
            self.__sock=socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.__sock.connect(self.__address)
        except EOFError as e:
            print(e)
            raise Exception("Client was not able to connect.")
    
    def disconnect(self):
        try:
            self.__sock.close()
        except:
            pass
    
    def __getattr__(self, __name:str):
        def execute(*args, **kwargs):
            self.__sock.sendall(json.dumps((__name, args,kwargs)).encode())

            response=json.loads(self.__sock.recv(SIZE).decode())

            return response
        return execute