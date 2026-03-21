# server.py
import asyncio
import websockets

CLIENTS = set()

async def handler(websocket):
    # Registrar cliente
    CLIENTS.add(websocket)
    try:
        async for message in websocket:
            print("Mensaje recibido:", message)
            # Reenviar a todos los clientes conectados
            for client in CLIENTS:
                if client != websocket:  # opcional: no reenviar al que envió
                    await client.send(message)
    except:
        pass
    finally:
        CLIENTS.remove(websocket)

# Inicia servidor en localhost:8000
async def main():
    async with websockets.serve(handler, "0.0.0.0", 8000):
        print("Servidor WebSocket escuchando en ws://localhost:8000")
        await asyncio.Future()  # Mantenerlo corriendo

asyncio.run(main())
